import os
import json
import time

from dotenv import load_dotenv
from groq import Groq
from groq import RateLimitError


load_dotenv()


client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def analyze_repository(user_query: str):

    with open(
        "System_Prompt.txt",
        "r",
        encoding="utf-8"
    ) as file:

        system_prompt = file.read()

    message_history = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_query
        }
    ]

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

                print("\n🤖 FINAL OUTPUT:\n")

                final_output = content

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



query = """
Repository Structure:

backend/
├── routes/
├── auth/
├── models.py
├── database.py
├── requirements.txt

requirements.txt contains:
- fastapi
- sqlalchemy
- psycopg2
- pyjwt

Question:
Explain the JWT authentication flow
and tell which file probably handles it.
"""

result = analyze_repository(query)

print("\n========================")
print("FINAL RESULT")
print("========================\n")

print(result)