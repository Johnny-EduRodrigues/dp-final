from pony.orm import *
import datetime
import random
import os

db = Database()

if os.path.exists('bus_trips.sqlite'):
    try:
        os.remove('bus_trips.sqlite')
        print("Arquivo 'bus_trips.sqlite' antigo foi removido")
    except PermissionError:
        print("Erro: Não foi possível remover o arquivo 'bus_trips.sqlite'. provavelmente está aberto")
        print("Tente fechar o site e dps tenta.")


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
        return ultima_parada.cidade if ultima_parada else "Destino Não Definida"
    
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



db.bind(provider='sqlite', filename='bus_trips.sqlite', create_db=True)
db.generate_mapping(create_tables=True)


@db_session
def popular_tabelas():
    if Empresa.select().count() > 0:
        print("tabela já foi populada")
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

    print("deu certo")
    
@db_session
def deletarUsuarios(): #e ser demitido
    select(u for u in Usuario).delete()
    print("deu certo")
# deletarUsuarios()

@db_session
def deletar_Empresas():
    select(e for e in Empresa).delete()
    print("deu bom")
# deletar_Empresas() 

@db_session
def deletar_Rotas():
    select(r for r in Rota).delete()
    print("foi")
#deletar_rota() 

