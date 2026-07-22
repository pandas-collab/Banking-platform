if settings.DATABASE_URL.startswith("sqlite"):
    # SQLite specific configuration
    engine = create_engine(
        settings.DATABASE_URL,
        poolclass=StaticPool,
        connect_args={
            "check_same_thread": False,
            "timeout": 20,
        },
        echo=settings.DEBUG,
        future=True,
    )
else:
    # PostgreSQL/MySQL configuration
    engine = create_engine(
        settings.DATABASE_URL,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW,
        pool_timeout=settings.DATABASE_POOL_TIMEOUT,
        pool_recycle=settings.DATABASE_POOL_RECYCLE,
        pool_pre_ping=True,
        echo=settings.DEBUG,
        future=True,
    )

# Create SessionLocal class
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    future=True,
)

# Create Base class for models
Base = declarative_base()


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set SQLite pragma for better performance and foreign key support."""
    if "sqlite" in str(dbapi_connection):
        cursor = dbapi_connection.cursor()
        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys=ON")
        # Set journal mode for better concurrency
        cursor.execute("PRAGMA journal_mode=WAL")
        # Set synchronous mode for better performance
        cursor.execute("PRAGMA synchronous=NORMAL")
        # Set temp store in memory
        cursor.execute("PRAGMA temp_store=memory")
        # Set cache size (negative value means KB)
        cursor.execute("PRAGMA cache_size=-64000")
        cursor.close()


@event.listens_for(Engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Log slow queries if debug is enabled."""
    if settings.DEBUG:
        context._query_start_time = time.time()


@event.listens_for(Engine, "after_cursor_execute")
def receive_after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """Log slow queries if debug is enabled."""
    if settings.DEBUG:
        total = time.time() - context._query_start_time
        if total > settings.DATABASE_SLOW_QUERY_THRESHOLD:
            logger.warning(
                f"Slow query detected: {total:.4f}s - {statement[:100]}..."
            )


def get_db() -> Generator[Session, None, None]:
    """
    Get database session.
    
    Yields:
        Session: SQLAlchemy database session
        
    Raises:
        Exception: If database connection fails
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


def create_db_and_tables():
    """
    Create database tables.
    
    This should only be used for testing or initial setup.
    In production, use Alembic migrations.
    """
    try:
        # Import all models to ensure they are registered with Base
        from app.models.user import User, RefreshToken
        from app.models.customer import Customer, KYCDocument
        from app.models.account import Account
        from app.models.transaction import Transaction
        from app.models.loan import Loan, LoanRepayment
        from app.models.card import Card
        from app.models.beneficiary import Beneficiary
        from app.models.audit import AuditLog
        
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")
        raise


def drop_db_and_tables():
    """
    Drop all database tables.
    
    WARNING: This will delete all data!
    Should only be used in testing environments.
    """
    try:
        if settings.ENVIRONMENT == "production":
            raise ValueError("Cannot drop tables in production environment")
            
        Base.metadata.drop_all(bind=engine)
        logger.warning("All database tables dropped")
    except Exception as e:
        logger.error(f"Error dropping database tables: {str(e)}")
        raise


def check_db_connection() -> bool:
    """
    Check if database connection is working.
    
    Returns:
        bool: True if connection is successful, False otherwise
    """
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        logger.info("Database connection check successful")
        return True
    except Exception as e:
        logger.error(f"Database connection check failed: {str(e)}")
        return False


class DatabaseManager:
    """Database manager for handling connections and transactions."""
    
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
    
    def get_session(self) -> Session:
        """Get a new database session."""
        return self.SessionLocal()
    
    def health_check(self) -> dict:
        """
        Perform database health check.
        
        Returns:
            dict: Health check results
        """
        try:
            with self.engine.connect() as conn:
                result = conn.execute("SELECT 1").fetchone()
                if result and result[0] == 1:
                    return {
                        "status": "healthy",
                        "database": "connected",
                        "pool_size": self.engine.pool.size(),
                        "checked_out_connections": self.engine.pool.checkedout(),
                    }
                else:
                    return {
                        "status": "unhealthy",
                        "database": "query_failed",
                        "error": "SELECT 1 query did not return expected result"
                    }
        except Exception as e:
            return {
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e)
            }
    
    def close_all_connections(self):
        """Close all database connections."""
        try:
            self.engine.dispose()
            logger.info("All database connections closed")
        except Exception as e:
            logger.error(f"Error closing database connections: {str(e)}")


# Global database manager instance
db_manager = DatabaseManager()


def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance."""
    return db_manager