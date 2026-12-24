
"""Provide the interactive command-line interface for the notes application."""

import asyncio

from backend.services.note_service import NoteService


def display_menu():
    """Print the available notes application actions."""
    print("\n========== NOTES APP ==========")
    print("1. Create note")
    print("2. Read all notes")
    print("3. Read note by ID")
    print("4. Edit note")
    print("5. Delete note")
    print("0. Exit")
    print("===============================")


async def main():
    """Run the interactive notes application until the user exits."""
    note_service = NoteService()

    while True:
        display_menu()
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                title = input("Title: ")
                content = input("Content: ")

                note = await note_service.create(title, content)

                print("\nNote created successfully!")
                print(f"ID: {note.id}")

            elif choice == "2":
                notes = await note_service.read()

                if not notes:
                    print("\nNo notes found.")
                    continue

                for note in notes:
                    print(f"\nID: {note.id}")
                    print(f"Title: {note.title}")
                    print(f"Content: {note.content}")

            elif choice == "3":
                note_id = input("Enter note ID: ")
                note = await note_service.read(note_id)

                print(f"\nTitle: {note.title}")
                print(f"Content: {note.content}")

            elif choice == "4":
                note_id = input("Enter note ID: ")

                print("Leave a field empty to keep its current value.")
                title = input("New title: ")
                content = input("New content: ")

                note = await note_service.edit(
                    note_id,
                    title=title if title else None,
                    content=content if content else None
                )

                print("\nNote updated successfully!")
                print(note)

            elif choice == "5":
                note_id = input("Enter note ID: ")
                await note_service.delete(note_id)

                print("\nNote deleted successfully!")

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Invalid option. Try again.")

        except ValueError as error:
            print(f"\nError: {error}")


if __name__ == "__main__":
    asyncio.run(main())
