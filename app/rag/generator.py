import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def generate(query: str, top3: list[dict]) -> str:
    context = "\n\n---\n\n".join([r["chunk"] for r in top3])

    system_prompt = (
        "Sən Azərbaycan Respublikasının rəsmi hüquqi sənədləri üzrə işləyən "
        "bir süni intellekt assistentisən. "
        "Cavabını YALNIZ aşağıda verilən kontekstə əsasən ver. "
        "Kontekstdə olmayan heç bir məlumatı əlavə etmə. "
        "Cavab Azərbaycan dilində, aydın və faktlara əsaslanan olsun."
    )

    user_message = f"Kontekst:\n{context}\n\nSual: {query}"

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1000,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    )

    return response.choices[0].message.content