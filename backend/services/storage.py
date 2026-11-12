
"""Provide temporary in-memory storage for notes and groups."""


class Storage:
    """Keep notes and groups in memory during the application lifetime."""

    def __init__(self):
        """Initialize empty dictionaries for notes and groups."""
        self.notes = {}
        self.groups = {}

    def get_all(self):
        """Return all stored notes.

        Returns:
            A dictionary mapping note IDs to note dictionaries.
        """
        return self.notes

    def save_all(self, notes):
        """Replace all stored notes.

        Args:
            notes: Dictionary mapping note IDs to note dictionaries.
        """
        self.notes = notes

    def get_groups(self):
        """Return all stored groups.

        Returns:
            A dictionary mapping group IDs to group dictionaries.
        """
        return self.groups

    def save_groups(self, groups):
        """Replace all stored groups.

        Args:
            groups: Dictionary mapping group IDs to group dictionaries.
        """
        self.groups = groups
