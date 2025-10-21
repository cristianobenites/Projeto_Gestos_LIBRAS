from google import genai
from app.core.config import settings

INSTRUCTIONS_PT = """
Você é um assistente de ensino de Libras. Tarefa em duas etapas:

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

1) EXTRACTION: from the input, extract only the phrase to be learned (remove meta-requests like “teach me”, “I want to learn”, “the phrase”, politeness).
2) NEUTRALIZATION (Portuguese-neutral, Libras-friendly gloss style):
   - lowercase, no punctuation;
   - keep only core content words;
   - drop articles and politeness;
   - normalize “you/you all” to “voce/voces” if present in Portuguese snippets;
   - prefer infinitive/base verb form (e.g., “gostar”, “comer”);
   - use simple SVO order when it helps clarity;
   - do not add words, explanations, or translation.

Return ONLY the final neutral phrase, single line.

Examples:
- Input: "I want to learn the phrase eu gosto de voce"
  → Extracted: "eu gosto de voce"
  → Final: "eu gostar voce"

- Input: "please teach how to say bom dia para todos"
  → Extracted: "bom dia para todos"
  → Final: "bom dia todos"
"""

class LLMClient:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_MODEL

    def _build_prompt(self, message: str, lang: str) -> str:
        # usa instruções em PT por padrão; EN só quando explicitamente en-us
        base = INSTRUCTIONS_EN if (lang or "").lower().startswith("en") else INSTRUCTIONS_PT
        return f"{base}\n\nTexto de entrada:\n\"\"\"\n{message}\n\"\"\"\n\nSaída final (apenas a frase neutra):"

    def extract_phrase(self, message: str, lang: str) -> str:
        """
        Extrai a frase que deve ser aprendida E já normaliza para um
        'Português neutro para Libras' (glossa-friendly).
        Retorna uma única linha, sem pontuação.
        """
        prompt = self._build_prompt(message, lang)
        try:
            resp = self.client.models.generate_content(model=self.model, contents=prompt)
            return (resp.text or "").strip().replace("\n", " ")
        except Exception as e:
            # fallback simples: devolve a mensagem original "limpa"
            # (mantendo o serviço funcionando mesmo se a LLM falhar)
            return message.lower().strip()
