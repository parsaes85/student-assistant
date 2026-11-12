"""Provide temporary in-memory storage for notes."""


class Storage:
    """Keep notes in a dictionary for the lifetime of the application."""

    def __init__(self):
        """Create an empty dictionary for notes."""
        self.notes = {}

    def get_all(self):
        """Return the dictionary containing all notes.

        Returns:
            A dictionary mapping note IDs to note dictionaries.
        """
        return self.notes

    def save_all(self, notes):
        """Replace the stored notes dictionary.

        Args:
            notes: Dictionary mapping note IDs to note dictionaries.
        """
        self.notes = notes