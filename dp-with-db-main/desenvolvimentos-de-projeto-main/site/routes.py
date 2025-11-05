from main import app
from flask import render_template, redirect, url_for, request, flash, session
from pony.orm import db_session, select, desc
from banco import Viagem, Usuario, commit, Rota, Parada 


@app.route('/')
@db_session 
def menu():
    
    user_name = session.get('user_name', None) 
    

    viagens_destaque = Viagem.select()[:6] 
        
   
    return render_template("menu.html", viagens=viagens_destaque, user_name=user_name)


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
    return redirect(url_for('menu'))

@app.route("/termo")
def termo():
  
    return render_template("termo.html")
