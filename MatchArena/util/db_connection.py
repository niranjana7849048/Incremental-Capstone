import pyodbc

from util.property_util import PropertyUtil


class DBConnection:

    connection = None

    @staticmethod
    def get_connection():

        if DBConnection.connection is None:
            connection_string = PropertyUtil.get_property_string()

            DBConnection.connection = pyodbc.connect(
                connection_string
            )

        return DBConnection.connection