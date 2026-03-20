import os
from google import genai

def summarize_articles(articles: list[dict]) -> str:
    """
    Summarize a list of articles using the Gemini API.
    Reads GEMINI_API_KEY from environment variables.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        # Missing or invalid API key
        return "Warning: GEMINI_API_KEY is missing or invalid. Summary could not be generated."

    client = genai.Client(api_key=api_key)
    
    # Prepare prompt text
    prompt = "Please provide an insightful summary of the following IT news articles:\n\n"
    for idx, article in enumerate(articles, 1):
        prompt += f"{idx}. {article['title']}\n"
        prompt += f"Summary snippet: {article['summary'][:300]}...\n\n"
    
    prompt += "Synthesize the main trends or key takeaways from these articles in a few sentences in Korean."

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"Error generating summary: {str(e)}"
