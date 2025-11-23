import os
from db_utils import init_db

if __name__ == '__main__':
    init_db()
    print('Esquema creado en app.db')
