import uuid

from sqlalchemy import Column, ForeignKey, String, Table, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


class Note(Base):
    """SQLAlchemy model for a note."""
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    view: Mapped[int] = mapped_column(nullable=False, default=0)
    groups: Mapped[list["Group"]] = relationship(
        secondary="group_notes",
        back_populates="notes",
    )


group_notes = Table(
    "group_notes",
    Base.metadata,
    Column(
        "group_id",
        ForeignKey("groups.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "note_id",
        ForeignKey("notes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Group(Base):
    """SQLAlchemy model for a group of notes."""

    __tablename__ = "groups"
    __table_args__ = (
        UniqueConstraint("name_key", name="uq_groups_name_key"),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    name_key: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    notes: Mapped[list[Note]] = relationship(
        secondary=group_notes,
        back_populates="groups",
        lazy="selectin",
    )

    @property
    def note_ids(self) -> list[int]:
        """Return the IDs of notes currently in the group."""
        return [note.id for note in self.notes]