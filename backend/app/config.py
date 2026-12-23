import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sp23-bse-131-educore-secret-key-2026')
    TOKEN_EXPIRES_SECONDS = int(os.environ.get('TOKEN_EXPIRES_SECONDS', 86400))  # 24 hours

    DB_USER = os.environ.get('DB_USER')
    DB_PASSWORD = os.environ.get('DB_PASSWORD')
    DB_HOST = os.environ.get('DB_HOST', 'database')
    DB_PORT = os.environ.get('DB_PORT', '5432')
    DB_NAME = os.environ.get('DB_NAME')

    raw_url = os.environ.get('DATABASE_URL')
    if raw_url:
        if raw_url.startswith('postgres://'):
            raw_url = raw_url.replace('postgres://', 'postgresql+psycopg2://', 1)
        elif raw_url.startswith('postgresql://'):
            raw_url = raw_url.replace('postgresql://', 'postgresql+psycopg2://', 1)
        SQLALCHEMY_DATABASE_URI = raw_url
    elif DB_USER and DB_PASSWORD and DB_NAME:
        SQLALCHEMY_DATABASE_URI = (
            f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )
    else:
        base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
        db_path = os.path.join(base_dir, 'educore_local.db').replace('\\', '/')
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
    }
