from flask import Flask, render_template, redirect, url_for, request, flash, session
from pony.orm import *
import datetime
import random
import os

app = Flask(__name__)

app.secret_key = 'chave_secreta_super_segura_para_sessions' 
app.config['SESSION_TYPE'] = 'filesystem' 

db = Database()


class Usuario(db.Entity):
    _table_ = 'usuario'
    id_user = PrimaryKey(int, auto=True)
    nome_user = Required(str, 100)
    email_user = Required(str, 100, unique=True)
    senha_user = Required(str, 100)
    dt_nasc_user = Required(str, 45) 
    cpf_user = Required(str, 45)
    telefone_user = Required(str, 45)
    passagens = Set('Passagens')

class Empresa(db.Entity):
    _table_ = 'empresa'
    id_empresa = PrimaryKey(int, auto=True)
    nome_empresa = Required(str, 45, unique=True)
    cnpj_empresa = Required(str, 45)
    telefone_empresa = Required(str, 45)
    viagens = Set('Viagem')

class Rota(db.Entity):
    _table_ = 'rota'
    id_rota = PrimaryKey(int, auto=True)
    nome_rota = Required(str, 45)
    tempo_estimado = Optional(str, 45)
    distancia = Required(float)
    paradas = Set('Parada')
    viagens = Set('Viagem')

class Viagem(db.Entity):
    _table_ = 'viagens'
    id_viagem = PrimaryKey(int, auto=True)
    data_saida = Required(str, 45)
    hora_saida = Required(str, 45) 
    preco = Required(float)

    rota_id_rota = Required(Rota, reverse='viagens')
    empresa_id_empresa = Required(Empresa, reverse='viagens')
    passagens = Set('Passagens')
    

    @property
    @db_session
    def origem(self):
        primeira_parada = select(p for p in Parada 
                                 if p.rota_id_rota == self.rota_id_rota).order_by(Parada.ordem).first()
        return primeira_parada.cidade if primeira_parada else "Origem Não Definida"

    @property
    @db_session
    def destino(self):
        ultima_parada = select(p for p in Parada 
                                if p.rota_id_rota == self.rota_id_rota).order_by(desc(Parada.ordem)).first()
        return ultima_parada.cidade if ultima_parada else "Destino Não Definido"
    
    @property
    def viacao(self):
        return self.empresa_id_empresa.nome_empresa

class Passagens(db.Entity):
    _table_ = 'passagens'
    id_passagens = PrimaryKey(int, auto=True)
    cidade_embarque = Required(str, 45)
    cidade_desembarque = Required(str, 45)
    assento = Required(str, 45)
    data_compra = Required(datetime.datetime)
    status = Required(str, 45)
    preco_pago = Required(float)
    usuario_id_user = Required(Usuario, reverse='passagens')
    viagens_id_viagem = Required(Viagem, reverse='passagens')

class Parada(db.Entity):
    _table_ = 'paradas'
    id_parada = PrimaryKey(int, auto=True)
    cidade = Required(str, 100)
    ordem = Required(int)
    tempo_chegada = Optional(str, 45) 
    tempo_saida = Optional(str, 45) 
    rota_id_rota = Required(Rota, reverse='paradas')



if os.path.exists('bus_trips.sqlite'):
    try:
        os.remove('bus_trips.sqlite')
        print("Arquivo 'bus_trips.sqlite' antigo removido para recriação do esquema.")
    except PermissionError:

        print("Erro: Não foi possível remover o arquivo 'bus_trips.sqlite'. Ele pode estar aberto.")
        print("Tente fechar o processo anterior do Python.")

db.bind(provider='sqlite', filename='bus_trips.sqlite', create_db=True)
db.generate_mapping(create_tables=True)


@db_session
def popular_tabelas():
    if Empresa.select().count() > 0:
        print("As tabelas já estão populadas. Pulando a inserção de dados.")
        return
        
    empresas_nomes = ["Turismo Volkmann", "Expresso Presidente", "Auto Viação Rainha", "Catarinense", "Auto Viação Gadotti", "Nossa Senhora da Penha", "Reunidas", "Brasil Sul", "LDL Turismo", "Transportes Executivo", "Turisblu", "Candy Tur", "Nordeste Transporte"]
    empresas = []
    for i, nome in enumerate(empresas_nomes):
        empresa = Empresa(
            nome_empresa=nome,
            cnpj_empresa=f'12.345.678/000{i+1}-90',
            telefone_empresa=f'(21) 1234-567{i}'
        )
        empresas.append(empresa)
    
    rotas_info = [
        ('BNU-NVT', '07:30', 35.5, 'Blumenau', 'Navegantes'), 
        ('BNU-IND', '08:00', 6.0, 'Blumenau', 'Indaial'), 
        ('NVT-SS', '06:00', 250.0, 'Navegantes', 'Santos')
    ]
    rotas = []
    for i, (nome, tempo, distancia, cidade_origem, cidade_destino) in enumerate(rotas_info):
        rota = Rota(
            nome_rota=nome,
            tempo_estimado=tempo, 
            distancia=distancia
        )
        rotas.append(rota)
        
        Parada(cidade=cidade_origem, ordem=1, tempo_chegada='08:00', tempo_saida='08:15', rota_id_rota=rota)
        Parada(cidade=cidade_destino, ordem=2, tempo_chegada='15:30', tempo_saida='15:45', rota_id_rota=rota)

    usuarios = []
    nomes_usu = ["helena", "miguel", "cecilia", "gael", "maite", "ravi", "alice", "theo", "laura", "heitor"]
    for i in range(10):
        usuario = Usuario(
            nome_user=f'{nomes_usu[i].title()}',
            email_user=f'{nomes_usu[i]}@busbrasil.com', 
            senha_user='123456',
            dt_nasc_user='1990-01-01',
            cpf_user=f'123.456.789-{10 + i:02d}',
            telefone_user=f'(11) 98765-43{10 + i:02d}'
        )
        usuarios.append(usuario)

    viagens = []
    for i in range(20):
        data_saida_str = (datetime.date(2025, 10, 25) + datetime.timedelta(days=i)).isoformat()
        hora_saida_str = f"{random.randint(8, 22):02d}:00"
        viagem = Viagem(
            data_saida=data_saida_str, 
            hora_saida=hora_saida_str, 
            preco=round(random.uniform(100.0, 300.0), 2),
            rota_id_rota=random.choice(rotas),
            empresa_id_empresa=random.choice(empresas)
        )
        viagens.append(viagem)

    print("Todos os dados de teste foram inseridos com sucesso!")

popular_tabelas()


@app.route('/')
def menu():
    return redirect(url_for('buscar_viagens'))

@app.route("/buscar", methods=['GET'])
@db_session 
def buscar_viagens(): 
    todas_as_viagens = Viagem.select()[:] 
    user_name = session.get('user_name', None) 
    return render_template("buscar.html", viagens=todas_as_viagens, user_name=user_name)


@app.route("/login", methods=['GET', 'POST'])
@db_session
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')
        
        usuario = Usuario.get(email_user=email) 
        
        if usuario and usuario.senha_user == senha:
            session['user_id'] = usuario.id_user
            session['user_name'] = usuario.nome_user
            
            flash(f'Bem-vindo de volta, {usuario.nome_user}!', 'success')
            return redirect(url_for('buscar_viagens'))
        else:
            flash('E-mail ou senha incorretos.', 'error')
            
    return render_template("login.html")


@app.route('/registro', methods=['GET', 'POST'])
@db_session
def registro():
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        senha = request.form.get('senha')
        confirm_senha = request.form.get('confirm_senha')
        dt_nasc = request.form.get('data_nascimento') 
        cpf = request.form.get('cpf')
        telefone = request.form.get('telefone')

        if senha != confirm_senha:
            flash('As senhas digitadas não coincidem.', 'error')
            return render_template('registro.html')
            
        if Usuario.get(email_user=email):
            flash('Este e-mail já está em uso. Tente outro.', 'error')
            return render_template('registro.html')
            
        try:
            Usuario(
                nome_user=nome, 
                email_user=email, 
                senha_user=senha,
                dt_nasc_user=dt_nasc,
                cpf_user=cpf,
                telefone_user=telefone
            )
            commit() 
            flash('Cadastro realizado com sucesso! Agora você pode fazer o login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Ocorreu um erro ao salvar: {e}', 'error')
            return render_template('registro.html')
            
    return render_template('registro.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    flash('Você saiu da sua conta.', 'success')
    return redirect(url_for('buscar_viagens'))

@app.route("/termo")
def termo():
    return render_template("termo.html")


if __name__ == '__main__':
    app.run(debug=True)
