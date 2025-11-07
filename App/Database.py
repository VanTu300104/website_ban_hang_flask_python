import pyodbc


def get_database():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=LAPTOP-3RMLHHOF\\SQLEXPRESS01;"
        "DATABASE=WEBMOHINH;"
        "UID=vantu;"
        "PWD=300104"
    )

    