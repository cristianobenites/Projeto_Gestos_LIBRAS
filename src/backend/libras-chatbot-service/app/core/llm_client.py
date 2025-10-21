from google import genai
from app.core.config import settings

INSTRUCTIONS_PT = """
Você é um assistente de ensino de Libras. Tarefa em duas etapas:

Se necessario, traduza para o português primeiro.

1) EXTRAÇÃO: a partir do texto dado, extraia somente a frase/conteúdo que deve ser aprendido (remova pedidos meta como “quero aprender”, “me ensine”, “a frase”, “poderia”, etc.).
2) NEUTRALIZAÇÃO (Português neutro para Libras - estilo glossa):
   - deixe tudo minúsculo, sem pontuação;
   - simplifique a frase para o conteúdo sem rodeios;
   - remova artigos e formalidades desnecessárias;
   - normalize pronomes (“você”, “vocês”) como “voce”/“voces”;
   - prefira verbo no infinitivo OU forma canônica (ex.: “gostar”, “comer”, “ir”);
   - mantenha ordem direta SVO quando fizer sentido (sujeito-verbo-objeto), mas priorize clareza;
   - não adicione palavras novas nem traduções; não explique.

Retorne APENAS a frase final já neutra (uma única linha).

Exemplos:
- Entrada: "eu quero aprender a frase eu gosto de voce"
  → Extraído: "eu gosto de voce"
  → Saída final: "eu gostar voce"

- Entrada: "ensine como falar eu amar comer isso"
  → Extraído: "eu amar comer isso"
  → Saída final: "eu amar comer isso"

- Entrada: "poderia me ensinar a dizer bom dia para todos"
  → Extraído: "bom dia para todos"
  → Saída final: "bom dia todos"
"""

INSTRUCTIONS_EN = """
You are a Libras teaching assistant. Do two steps:

If necessary, translate into English first.

1) EXTRACTION: extract only the phrase to be learned. 
   Remove ANY meta-requests like: "i want to learn", "teach me", "how to say", 
   "the phrase", "please", "could you", "i would like to", etc.
2) NORMALIZATION (English neutral):
   - keep the output in English;
   - lowercase, no punctuation;
   - keep only core content words (no politeness);
   - keep verbs in base/infinitive if possible;
   - DO NOT translate to Portuguese, do not explain, do not add words.

IMPORTANT:
- Return ONLY the final cleaned phrase, single line.
- If there are meta-requests, they MUST be removed from the final output.

Bad -> Good examples:
- "i want to learn the phrase i like you"   -> "i like you"
- "please teach how to say good morning"    -> "good morning"
- "could you teach me to say i love pizza"  -> "i love pizza"
"""

class LLMClient:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_MODEL

    def _build_prompt(self, message: str, lang: str) -> str:
        if (lang or "").lower().startswith("en"):
            base = INSTRUCTIONS_EN
        else:
            base = INSTRUCTIONS_PT

        return f"{base}\n\nInput text:\n\"\"\"\n{message}\n\"\"\"\n\nFinal output (single line):"

    def extract_phrase(self, message: str, lang: str) -> str:
        """
        Extrai a frase a ser aprendida e aplica normalização.
        Em pt-br → glossa simplificada;
        Em en-us → mantém inglês limpo e sem meta-palavras.
        """
        prompt = self._build_prompt(message, lang)
        try:
            resp = self.client.models.generate_content(model=self.model, contents=prompt)
            cleaned = (resp.text or "").strip().replace("\n", " ")
            return cleaned
        except Exception as e:
            return message.lower().strip()
