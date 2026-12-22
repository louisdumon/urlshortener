import os

def build_url() -> str:
    user = os.environ["DB_USER"]
    host = os.environ["DB_HOST"]
    port = os.environ["DB_PORT"]
    name = os.environ["DB_NAME"]
    pwfile = os.environ["DB_PASSWORD_FILE"]
    try:
        with open(pwfile, 'r') as f:
            pw = f.readline().strip()
    except Exception as e:
        raise e

    return f"postgresql://{user}:{pw}@{host}:{port}/{name}"