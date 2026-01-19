from langchain_ollama import ChatOllama
from config.setting import load_email_prompt
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
import re

llm = ChatOllama(model="llama3")
email_prompt_text = load_email_prompt()


def clean_email_output(email_text: str) -> str:
    """
    Remove preamble phrases that LLM sometimes adds before the actual email
    """
    # List of common preamble phrases to remove
    preambles = [
        r"^Here is the corrected email:\s*\n*",
        r"^Here is the email:\s*\n*",
        r"^Here's the corrected email:\s*\n*",
        r"^Here's the email:\s*\n*",
        r"^Here is a corrected email:\s*\n*",
        r"^Here is an email:\s*\n*",
        r"^The corrected email is:\s*\n*",
        r"^The email is:\s*\n*",
        r"^Corrected email:\s*\n*",
        r"^Email:\s*\n*",
    ]

    # Try to remove any matching preamble
    cleaned = email_text
    for preamble in preambles:
        cleaned = re.sub(preamble, "", cleaned,
                         flags=re.IGNORECASE | re.MULTILINE)

    # Remove any leading/trailing whitespace
    cleaned = cleaned.strip()

    return cleaned


class EmailMemory:
    """Store conversation history and user feedback for email generation"""

    def __init__(self):
        self.feedback_history = []
        self.generation_count = 0
        self.previous_email = None  # Store previous email for correction

    def add_feedback(self, feedback: str):
        """Add user feedback about what was wrong with the generation"""
        self.feedback_history.append(feedback)

    def set_previous_email(self, email: str):
        """Store the previous email draft"""
        self.previous_email = email

    def get_feedback_context(self) -> str:
        """Format feedback history for inclusion in the prompt"""
        if not self.feedback_history:
            return ""

        feedback_text = "\n\nPREVIOUS FEEDBACK FROM USER (IMPORTANT - Address these issues):\n"
        for i, feedback in enumerate(self.feedback_history, 1):
            feedback_text += f"{i}. {feedback}\n"

        return feedback_text

    def clear(self):
        """Clear memory for new email"""
        self.feedback_history = []
        self.generation_count = 0
        self.previous_email = None


memory = EmailMemory()


def generate_email(recipient: str, subject: str, context: str):
    memory.generation_count += 1

    # Build enhanced template with memory
    if memory.generation_count > 1 and memory.previous_email:
        # For regeneration: Use correction-focused prompt
        enhanced_template = """You are an expert email editor.

Your task is to FIX ONLY THE SPECIFIC ISSUES mentioned in the feedback below.
KEEP EVERYTHING ELSE FROM THE ORIGINAL EMAIL UNCHANGED.

ORIGINAL EMAIL:
{original_email}

USER FEEDBACK (Fix ONLY these specific issues):
{feedback}

CRITICAL INSTRUCTIONS:
- DO NOT rewrite the entire email
- DO NOT change parts that weren't mentioned in the feedback
- ONLY fix the specific problems mentioned
- Keep the same structure, greeting, closing, and tone
- Keep the same content that wasn't criticized
- Make minimal changes - just fix what was requested
- DO NOT add phrases like "Here is the corrected email:" or similar
- Output ONLY the email itself, starting directly with "Subject:"

Output the corrected email now (start with "Subject:"):"""

        email_prompt = PromptTemplate(
            template=enhanced_template,
            input_variables=["original_email", "feedback"]
        )

        feedback_text = "\n".join(
            [f"- {fb}" for fb in memory.feedback_history])

        parser = StrOutputParser()
        chain = email_prompt | llm | parser
        result = chain.invoke({
            'original_email': memory.previous_email,
            'feedback': feedback_text
        })
    else:
        # First generation: Use original prompt
        enhanced_template = email_prompt_text

        email_prompt = PromptTemplate(
            template=enhanced_template,
            input_variables=["recipient", "subject", "context"]
        )

        parser = StrOutputParser()
        chain = email_prompt | llm | parser
        result = chain.invoke({
            'recipient': recipient,
            'subject': subject,
            'context': context
        })

    # Clean the output to remove preamble phrases
    result = clean_email_output(result)

    # Store this email for future corrections
    memory.set_previous_email(result)

    return result
