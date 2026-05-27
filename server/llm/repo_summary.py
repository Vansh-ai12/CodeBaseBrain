import os

from groq import Groq

from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

FILE_SUMMARY_PROMPT = """
Summarize this source code file.

Focus on:
- purpose
- functionality
- APIs
- classes
- responsibilities

Keep it concise.
"""

def summarize_file(
    relative_path: str,
    content: str
):

    truncated_content = content[:4000]

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",

        messages=[
            {
                "role": "system",
                "content": FILE_SUMMARY_PROMPT
            },

            {
                "role": "user",
                "content": f"""
File:
{relative_path}

Code:
{truncated_content}
"""
            }
        ],

        temperature=0.2
    )

    return {
        "file": relative_path,
        "summary": (
            response
            .choices[0]
            .message
            .content
        )
    }


def generate_repository_summary(
    file_summaries
):

    if not file_summaries:
        return "Repository summary unavailable."
    combined = "\n\n".join(
        [
            f"{item['file']}:\n"
            f"{item['summary']}"
            for item in file_summaries
        ]
    )

    combined = combined[:12000]

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",

        messages=[
            {
                "role": "system",
                "content": """
Generate a repository-wide architecture summary.

Explain:
- project purpose
- architecture
- backend/frontend flow
- authentication
- database usage
- APIs
- major modules
- technologies used
"""
            },

            {
                "role": "user",
                "content": combined
            }
        ],

        temperature=0.2
    )

    return (
        response
        .choices[0]
        .message
        .content
    )