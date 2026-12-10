from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from pacedj.models import Song, SongCreate
from pacedj.tables import SongRow


class DuplicateSongError(Exception):
    pass


class SongStore:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, data: SongCreate) -> Song:
        row = SongRow(**data.model_dump())
        self._session.add(row)
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            raise DuplicateSongError from error
        return Song.model_validate(row)

    def list_all(self, limit: int = 20) -> list[Song]:
        query = select(SongRow).order_by(SongRow.id).limit(limit)
        return [Song.model_validate(row) for row in self._session.scalars(query)]
