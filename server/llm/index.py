import os
import json
import time

from dotenv import load_dotenv
from groq import Groq
from groq import RateLimitError

from database import SessionLocal
from models import Project
from schemas import AnalysisCreateSchema



from langchain_qdrant import QdrantVectorStore

from langchain_huggingface import HuggingFaceEmbeddings

from qdrant_client.http.models import Filter, FieldCondition, MatchValue

from pydantic import ValidationError

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

BROAD_KEYWORDS = [
    "entire",
    "whole",
    "overall",
    "complete",
    "architecture",
    "codebase"
]

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

PROMPT_PATH = os.path.join(
    BASE_DIR,
    "System_Prompt.txt"
)



_vector_db = None


def keyword_search_score(
    query: str,
    text: str
):

    query_words = query.lower().split()

    text = text.lower()

    score = 0

    for word in query_words:

        if word in text:
            score += 1

    return score

def get_vector_db():

    global _vector_db
    langchain_embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    if _vector_db is None:

        _vector_db = QdrantVectorStore.from_existing_collection(
            url="http://localhost:6333",
            collection_name="repo_chunks",
            embedding=langchain_embeddings,
            content_payload_key="content",
        )

    return _vector_db




MAX_CONTEXT_CHARS = 12000


load_dotenv()


client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)



def load_system_prompt():

    try:

        with open(
            PROMPT_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            return file.read()

    except Exception as e:

        print(
            f"Failed to load prompt: {str(e)}"
        )

        return """
You are a helpful coding assistant.
Return valid JSON.
"""


def search_query_context(
    user_query: str,
    repo_url: str,
    project_id: str
):
    vector_db = get_vector_db()

    search_results = vector_db.similarity_search(
        query=user_query,
        k=15,
        filter=Filter(
            must=[
                FieldCondition(
                    key="repo_url",
                    match=MatchValue(value=repo_url)
                ),
                FieldCondition(
                    key="project_id",
                    match=MatchValue(
                        value=project_id
                    )
                )
            ]
        )
    )
    ranked_results = sorted(
        search_results,

        key=lambda result:
            keyword_search_score(
                user_query,
                result.page_content
            ),

        reverse=True
    )
    search_results = ranked_results[:5]

    if not search_results:
        return "No relevant context found."

    context = "\n\n---\n\n".join(
        [
            f"Content:\n{result.page_content}\n\n"
            f"Source: {result.metadata.get('file_path', 'N/A')}"
            for result in search_results
        ]
    )

    return context[:MAX_CONTEXT_CHARS]





def analyze_repository(user_query: str, repo_url:str,project_id:str):

    lower_query = user_query.lower()

    broad_query_score = sum(
        keyword in lower_query
        for keyword in BROAD_KEYWORDS
    )

    SYSTEM_PROMPT = load_system_prompt()

    if broad_query_score >= 2:

        db = SessionLocal()

        project = db.query(Project).filter(
            Project.pid == project_id
        ).first()

        repo_summary = project.repo_summary

        db.close()

        if not repo_summary:
            return {
                "type": "repository_summary",
                "summary": "Repository summary still generating."
            }

        return {
            "type": "repository_summary",
            "summary": repo_summary
        }

    user_query_context = search_query_context(user_query,repo_url,project_id)

    message_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    },

    {
        "role": "user",
        "content": (
            f"Repository Context:\n\n"
            f"{user_query_context}\n\n"
            f"User Question:\n{user_query}\n\n"
            f"Return ONLY valid JSON."
        )
    }
]

    if user_query_context == "No relevant context found.":

        print("⚠️ Warning: No relevant context found in vector similarity search.")

    completed_steps = set()

    max_iterations = 15

    current_iteration = 0

    while current_iteration < max_iterations:

        try:

            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=message_history,
                temperature=0.3,
                max_completion_tokens=1024,
                top_p=1,
                stream=False,
                response_format={
                    "type": "json_object"
                }
            )

            raw_response = (
                completion
                .choices[0]
                .message
                .content
            )
            print("\nRAW RESPONSE:\n")
            print(raw_response)
            print("\n")

            parsed_response = json.loads(
                raw_response
            )

            step = parsed_response.get(
                "step"
            )

            content = parsed_response.get(
                "content"
            )

          

            if step in completed_steps and step != "OUTPUT":

                print(
                    f"\n⚠️ Repeated step detected: {step}"
                )

                print(
                    "⚠️ Forcing final output generation...\n"
                )

                message_history.append(
                    {
                        "role": "user",
                        "content":
                        "Generate final OUTPUT now."
                    }
                )

                current_iteration += 1

                continue

            completed_steps.add(step)



            if step == "START":

                print("\n🔥 START:")
                print(content)



            elif step == "PLAN":

                print("\n🧠 PLAN:")
                print(content)



            elif step == "OBSERVE":

                print("\n👀 OBSERVE:")
                print(content)



            elif step == "ACTION":

                print("\n⚡ ACTION:")
                print(content)



            elif step == "REFLECT":

                print("\n🪞 REFLECT:")
                print(content)



            elif step == "OUTPUT":

                try:

                    validated_output = AnalysisCreateSchema(
                        **content
                    )

                except ValidationError as e:

                    raise Exception(
                        f"Invalid AI response structure: {str(e)}"
                    )

                final_output = validated_output.model_dump()

                print("\n🤖 FINAL OUTPUT:\n")

                final_output = validated_output.model_dump()

                print(
                    json.dumps(
                        final_output,
                        indent=4
                    )
                )

                return final_output

            else:

                print(
                    f"\n❌ Unknown step: {step}"
                )

                break



            message_history.append(
                {
                    "role": "assistant",
                    "content": raw_response
                }
            )

            current_iteration += 1



        except RateLimitError:

            print(
                "\n⏳ Rate limit hit. Waiting 20 seconds...\n"
            )

            time.sleep(20)

            continue



        except json.JSONDecodeError:

            print(
                "\n❌ Invalid JSON received from model\n"
            )

            break

      

        except Exception as e:

            print(
                f"\n❌ Error: {str(e)}\n"
            )

            raise e

    print(
        "\n⚠️ Max iterations or terminal step reached without producing a valid OUTPUT.\n"
    )

    raise Exception(
        "Analysis failed: Max iterations or terminal step reached without producing a valid OUTPUT."
    )


