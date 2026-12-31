
"""Provide business operations and validation for groups."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from backend.crud.group_cruds import GroupCRUD
from backend.db import SessionLocal
from backend.models import Group
from backend.setting import GROUPS_MAX_NAME_LENGTH


class GroupService:
    """Create, retrieve, update, and delete groups."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession] = SessionLocal,
    ):
        """Initialize the service with an async database session factory."""
        self.session_factory = session_factory

    async def create(self, name: str, description: str = "") -> Group:
        """Validate and persist a group."""
        name = self._validate_name(name)
        description = self._validate_description(description)

        async with self.session_factory() as session:
            crud = GroupCRUD(session)
            if await crud.get_group_by_name(name) is not None:
                raise ValueError("Group name already exists.")
            return await crud.create_group(name, description)

    async def read(self, group_id: str | None = None) -> list[Group] | Group:
        """Read all groups or retrieve one group by ID."""
        async with self.session_factory() as session:
            crud = GroupCRUD(session)
            if group_id is None:
                return await crud.get_groups()

            group = await crud.get_group(group_id)
            if group is None:
                raise ValueError("Group not found.")
            return group

    async def edit(
        self,
        group_id: str,
        name: str | None = None,
        description: str | None = None,
    ) -> Group:
        """Validate and persist updates to a group's name or description."""
        async with self.session_factory() as session:
            crud = GroupCRUD(session)
            group = await crud.get_group(group_id)
            if group is None:
                raise ValueError("Group not found.")

            if name is not None:
                name = self._validate_name(name)
                existing_group = await crud.get_group_by_name(name)
                if existing_group is not None and existing_group.id != group.id:
                    raise ValueError("Group name already exists.")

            if description is not None:
                description = self._validate_description(description)

            return await crud.update_group(group, name, description)

    async def delete(self, group_id: str) -> Group:
        """Delete an existing group without deleting its notes."""
        async with self.session_factory() as session:
            crud = GroupCRUD(session)
            group = await crud.get_group(group_id)
            if group is None:
                raise ValueError("Group not found.")
            return await crud.delete_group(group)

    async def add_note(self, group_id: str, note_id: int | str) -> Group:
        """Add an existing note to a group."""
        async with self.session_factory() as session:
            crud = GroupCRUD(session)
            group = await crud.get_group(group_id)
            if group is None:
                raise ValueError("Group not found.")

            note = await crud.get_note(self._validate_note_id(note_id))
            if note is None:
                raise ValueError("Note not found.")
            if note in group.notes:
                raise ValueError("Note already exists in this group.")

            return await crud.add_note(group, note)

    async def remove_note(self, group_id: str, note_id: int | str) -> Group:
        """Remove a note from a group without deleting the note."""
        async with self.session_factory() as session:
            crud = GroupCRUD(session)
            group = await crud.get_group(group_id)
            if group is None:
                raise ValueError("Group not found.")

            normalized_note_id = self._validate_note_id(note_id)
            note = next(
                (item for item in group.notes if item.id == normalized_note_id),
                None,
            )
            if note is None:
                raise ValueError("Note not found in this group.")
            return await crud.remove_note(group, note)

    def _validate_note_id(self, note_id: int | str) -> int:
        """Convert a note ID to its integer database key."""
        try:
            return int(note_id)
        except (TypeError, ValueError):
            raise ValueError("Note not found.") from None

    def _validate_name(self, name: str) -> str:
        """Validate and normalize a group name.

        Args:
            name: Group name to validate.

        Returns:
            The name with surrounding whitespace removed.

        Raises:
            ValueError: If the name is missing or exceeds the configured limit.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Group name is required.")

        name = name.strip()

        if len(name) > GROUPS_MAX_NAME_LENGTH:
            raise ValueError(
                f"Group name cannot exceed {GROUPS_MAX_NAME_LENGTH} characters."
            )

        return name

    def _validate_description(self, description: str) -> str:
        """Validate a group description.

        Args:
            description: Description to validate.

        Returns:
            The unchanged description.

        Raises:
            ValueError: If description is not a string.
        """
        if not isinstance(description, str):
            raise ValueError("Description must be a string.")

        return description
