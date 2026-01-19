from tools.email_tool import send_email_langchain_tool
from tools.email_generator import generate_email, memory
import sys
import os


def email_agent_flow(recipient: str, subject: str, context: str, attachments=None):
    """
    Full agent flow:
    1. Generate email with LLM
    2. Show email to user
    3. Ask for confirmation
    4. Send email if confirmed (with optional attachments)
    """
    if attachments:
        print(f"\n📎 {len(attachments)} attachment(s) will be included:")
        for filepath in attachments:
            filename = os.path.basename(filepath)
            if os.path.exists(filepath):
                size = os.path.getsize(filepath)
                size_str = f"{size/1024:.1f} KB" if size < 1024 * \
                    1024 else f"{size/(1024*1024):.1f} MB"
                print(f"  • {filename} ({size_str})")
            else:
                print(f"  ⚠️  Warning: {filepath} not found")

    while True:
        # Step 1: Generate email draft
        email_draft = generate_email(recipient, subject, context)

        print("\n" + "=" * 60)
        print("Generated Email:\n")
        print(email_draft)
        print("=" * 60)

        # Step 2: Ask for confirmation
        confirm = input(
            "\nDo you want to send this email? (yes/no): ").strip().lower()
        if confirm == "yes":
            # Step 3: Send email via LangChain tool with confirmation
            result = send_email_langchain_tool.invoke({
                "recipient_email": recipient,
                "subject": subject,
                "body": email_draft,
                "confirmed": True,
                "attachments": attachments
            })
            print("\n" + result)
            memory.clear()  # Clear memory after sending
            break

        elif confirm == "no":
            action = input(
                "\nWhat do you want to do?\n"
                "  [1] Provide feedback and regenerate email\n"
                "  [2] Exit\n"
                "Choice (1/2): "
            ).strip()

            if action == "1":
                feedback = input("\nPlease provide your feedback: ").strip()
                if feedback:
                    memory.add_feedback(feedback)
                    print(f"\nFeedback saved. Regenerating email...\n")
                else:
                    print("\nNo feedback provided. Regenerating anyway...\n")

            elif action == "2":
                print("\nExiting without sending the email.")
                memory.clear()
                sys.exit(0)

            else:
                print("\nInvalid choice. Regenerating email...\n")

        else:
            print("\nPlease answer 'yes' or 'no'.")


if __name__ == "__main__":
    # Example usage — replace with your own inputs or extend for CLI args
    recipient = "awesomesantosh98@gmail.com"
    subject = "Request for Collaboration"
    context = "Tagora Tech wants to collaborate with your company."

    # Optional: Add file attachments (provide full paths)
    # attachments = [
    #     r"C:\path\to\document.pdf",
    #     r"C:\path\to\image.jpg"
    # ]
    attachments = None  # Set to None for no attachments

    email_agent_flow(recipient, subject, context, attachments)
