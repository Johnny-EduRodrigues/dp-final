from flask import Flask
from banco import popular_tabelas


app = Flask(__name__)
app.secret_key = 'chave_secreta_super_segura_para_sessions' 
app.config['SESSION_TYPE'] = 'filesystem' 


from routes import *


if __name__ == "__main__":
    popular_tabelas() 
    app.run(debug=True)
