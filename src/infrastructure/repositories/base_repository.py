"""Base repository with common CRUD operations"""

from typing import Generic, TypeVar, Type, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from src.common.logger import logger
from src.common.exceptions import DatabaseError, NotFoundError

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """Base repository providing common database operations"""

    def __init__(self, model: Type[T], session: Session):
        """
        Initialize repository.

        Args:
            model: SQLAlchemy model class
            session: Database session
        """
        self.model = model
        self.session = session

    def add(self, entity: T) -> T:
        """
        Add a new entity to the database.

        Args:
            entity: Entity to add

        Returns:
            Added entity with ID populated

        Raises:
            DatabaseError: If database operation fails
        """
        try:
            self.session.add(entity)
            self.session.commit()
            self.session.refresh(entity)
            logger.info(f"Added {self.model.__name__}: {entity.id}")
            return entity
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Failed to add {self.model.__name__}: {e}")
            raise DatabaseError(f"Failed to add {self.model.__name__}: {str(e)}")

    def get_by_id(self, entity_id: int) -> Optional[T]:
        """
        Get entity by ID.

        Args:
            entity_id: Entity ID

        Returns:
            Entity if found, None otherwise
        """
        try:
            return self.session.query(self.model).filter(
                self.model.id == entity_id
            ).first()
        except SQLAlchemyError as e:
            logger.error(f"Failed to get {self.model.__name__} by ID: {e}")
            raise DatabaseError(f"Failed to retrieve {self.model.__name__}: {str(e)}")

    def get_all(self) -> List[T]:
        """
        Get all entities.

        Returns:
            List of all entities
        """
        try:
            return self.session.query(self.model).all()
        except SQLAlchemyError as e:
            logger.error(f"Failed to get all {self.model.__name__}: {e}")
            raise DatabaseError(f"Failed to retrieve {self.model.__name__} list: {str(e)}")

    def update(self, entity: T) -> T:
        """
        Update an existing entity.

        Args:
            entity: Entity to update

        Returns:
            Updated entity

        Raises:
            DatabaseError: If database operation fails
        """
        try:
            self.session.merge(entity)
            self.session.commit()
            logger.info(f"Updated {self.model.__name__}: {entity.id}")
            return entity
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Failed to update {self.model.__name__}: {e}")
            raise DatabaseError(f"Failed to update {self.model.__name__}: {str(e)}")

    def delete(self, entity_id: int) -> bool:
        """
        Delete an entity by ID.

        Args:
            entity_id: Entity ID

        Returns:
            True if deleted, False if not found

        Raises:
            DatabaseError: If database operation fails
        """
        try:
            entity = self.get_by_id(entity_id)
            if entity is None:
                return False

            self.session.delete(entity)
            self.session.commit()
            logger.info(f"Deleted {self.model.__name__}: {entity_id}")
            return True
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Failed to delete {self.model.__name__}: {e}")
            raise DatabaseError(f"Failed to delete {self.model.__name__}: {str(e)}")

    def exists(self, entity_id: int) -> bool:
        """
        Check if entity exists.

        Args:
            entity_id: Entity ID

        Returns:
            True if exists, False otherwise
        """
        try:
            return self.session.query(
                self.session.query(self.model).filter(
                    self.model.id == entity_id
                ).exists()
            ).scalar()
        except SQLAlchemyError as e:
            logger.error(f"Failed to check {self.model.__name__} existence: {e}")
            raise DatabaseError(f"Failed to check existence: {str(e)}")

    def count(self) -> int:
        """
        Count total entities.

        Returns:
            Total count
        """
        try:
            return self.session.query(self.model).count()
        except SQLAlchemyError as e:
            logger.error(f"Failed to count {self.model.__name__}: {e}")
            raise DatabaseError(f"Failed to count: {str(e)}")
