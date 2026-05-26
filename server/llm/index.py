import os
import json
import time

from dotenv import load_dotenv
from groq import Groq
from groq import RateLimitError

from schemas import AnalysisCreateSchema



from langchain_qdrant import QdrantVectorStore
from sentence_transformers import SentenceTransformer

from qdrant_client.http.models import Filter, FieldCondition, MatchValue

from pydantic import ValidationError

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

embeddings_model = SentenceTransformer(
    EMBEDDING_MODEL
)



vector_db = QdrantVectorStore.from_existing_collection(
    url="http://localhost:6333",
    collection_name="repo_chunks",
    embedding=embeddings_model,
)

MAX_CONTEXT_CHARS = 12000


load_dotenv()


client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def search_query_context(user_query: str,repo_url: str):

    search_results = vector_db.similarity_search(
        query=user_query,
        k=5,
        filter=Filter(
            must=[
                FieldCondition(
                    key="repo_url",
                    match=MatchValue(value=repo_url)
                )
            ]
        )
    )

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





def analyze_repository(user_query: str, repo_url:str):

    with open(
        "System_Prompt.txt",
        "r",
        encoding="utf-8"
    ) as file:

        system_prompt = file.read()

    user_query_context = search_query_context(user_query,repo_url)

    message_history = [
    {
        "role": "system",
        "content": system_prompt
    },
    {
        "role": "user",
        "content": (
            f"Repository Context:\n\n"
            f"{user_query_context}\n\n"
            f"User Question:\n{user_query}"
        )
    }
    ]

    if user_query_context == "No relevant context found.":

        raise Exception(
            "No semantic matches found"
        )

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

            break

    print(
        "\n⚠️ Max iterations reached.\n"
    )

    return None


