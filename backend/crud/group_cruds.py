"""Provide class-based database CRUD operations for groups."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.models import Group, Note


class GroupCRUD:
    """Create, retrieve, update, and delete groups and their memberships."""

    def __init__(self, session: AsyncSession):
        """Initialize CRUD operations with an async SQLAlchemy session."""
        self.session = session

    async def create_group(self, name: str, description: str = "") -> Group:
        """Create and persist a group."""
        group = Group(name=name, name_key=name.casefold(), description=description)
        self.session.add(group)
        await self.session.commit()
        await self.session.refresh(group)
        return group

    async def get_groups(self) -> list[Group]:
        """Return all groups, ordered by ID."""
        result = await self.session.execute(
            select(Group).options(selectinload(Group.notes)).order_by(Group.id)
        )
        return list(result.scalars().all())

    async def get_group(self, group_id: str) -> Group | None:
        """Return a group by ID, or ``None`` if it does not exist."""
        result = await self.session.execute(
            select(Group)
            .options(selectinload(Group.notes))
            .where(Group.id == group_id)
        )
        return result.scalar_one_or_none()

    async def get_group_by_name(self, name: str) -> Group | None:
        """Return a group matching a name without regard to case."""
        result = await self.session.execute(
            select(Group).where(Group.name_key == name.casefold())
        )
        return result.scalar_one_or_none()

    async def update_group(
        self,
        group: Group,
        name: str | None = None,
        description: str | None = None,
    ) -> Group:
        """Update provided fields of a group."""
        if name is not None:
            group.name = name
            group.name_key = name.casefold()
        if description is not None:
            group.description = description

        await self.session.commit()
        await self.session.refresh(group)
        return group

    async def delete_group(self, group: Group) -> Group:
        """Delete a group without deleting its notes."""
        await self.session.delete(group)
        await self.session.commit()
        return group

    async def get_note(self, note_id: int) -> Note | None:
        """Return a note by ID, or ``None`` if it does not exist."""
        return await self.session.get(Note, note_id)

    async def add_note(self, group: Group, note: Note) -> Group:
        """Add a note to a group and persist the membership."""
        group.notes.append(note)
        await self.session.commit()
        await self.session.refresh(group, attribute_names=["notes"])
        return group

    async def remove_note(self, group: Group, note: Note) -> Group:
        """Remove a note from a group without deleting the note."""
        group.notes.remove(note)
        await self.session.commit()
        await self.session.refresh(group, attribute_names=["notes"])
        return group
