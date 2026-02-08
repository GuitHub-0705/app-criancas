import streamlit as st
import pandas as pd
import os
import uuid
from datetime import datetime

# --- CONFIGURAÇÕES ---
ARQUIVO_DADOS = 'extrato_pontos.csv'
META_PONTOS = 100
VALOR_PREMIO = "R$ 10,00"
SENHA_PAIS = "1928"

st.set_page_config(page_title="App Pontos", layout="centered")

# --- TABELA DE REFERÊNCIA (A LEI DA CASA) ---
# Aqui você pode mudar os valores e as descrições como quiser
TABELA_REFERENCIA = [
    {"Categoria": "🏠 Tarefas", "Ação": "Arrumar a Cama", "Pontos": "+10"},
    {"Categoria": "🏠 Tarefas", "Ação": "Lavar a Louça", "Pontos": "+15"},
    {"Categoria": "🏠 Tarefas", "Ação": "Varrer / Aspirar", "Pontos": "+10"},
    {"Categoria": "🏠 Tarefas", "Ação": "Tirar o Lixo", "Pontos": "+5"},
    {"Categoria": "🏠 Tarefas", "Ação": "Guardar Brinquedos", "Pontos": "+10"},
    {"Categoria": "🏠 Tarefas", "Ação": "Fazer Dever de Casa", "Pontos": "+15"},
    {"Categoria": "🏠 Tarefas", "Ação": "Cuidar do Pet (Comida/Água)", "Pontos": "+10"},
    {"Categoria": "🏠 Tarefas", "Ação": "Dobrar Roupas", "Pontos": "+10"},
    
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Gritar / Birra", "Pontos": "-5"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Não falar obrigado/por favor/com licença", "Pontos": "-3"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Desobedecer ordem direta", "Pontos": "-10"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Refeição com o celular", "Pontos": "-10"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Fazer piadas/comentários preconceituosos", "Pontos": "-30"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Arrotar por gosto", "Pontos": "-10"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Cama bagunçada", "Pontos": "-5"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Bater / Brigar", "Pontos": "-20"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Mentir", "Pontos": "-15"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Não responder / Ignorar", "Pontos": "-2"},
    {"Categoria": "😡 Faltas (Ruim)", "Ação": "Falar Palavrão/xingar", "Pontos": "-15"},
]

# --- GERENCIAMENTO DE ESTADO ---
if 'crianca_ativa' not in st.session_state:
    st.session_state['crianca_ativa'] = 'Mateus'

# --- FUNÇÕES ---
def carregar_extrato():
    if not os.path.exists(ARQUIVO_DADOS):
        df = pd.DataFrame(columns=['ID', 'Data', 'Nome', 'Descricao', 'Pontos'])
        df.to_csv(ARQUIVO_DADOS, index=False, encoding='utf-8-sig')
        return df
    return pd.read_csv(ARQUIVO_DADOS, encoding='utf-8-sig')

def salvar_extrato(df):
    df.to_csv(ARQUIVO_DADOS, index=False, encoding='utf-8-sig')

def adicionar_transacao(nome, descricao, pontos):
    df = carregar_extrato()
    nova_linha = {
        'ID': str(uuid.uuid4()),
        'Data': datetime.now().strftime("%d/%m %H:%M"),
        'Nome': nome,
        'Descricao': descricao,
        'Pontos': pontos
    }
    df = pd.concat([df, pd.DataFrame([nova_linha])], ignore_index=True)
    salvar_extrato(df)
    st.success(f"Registrado: {descricao}")
    st.rerun()

def remover_transacao(id_transacao):
    df = carregar_extrato()
    df = df[df['ID'] != id_transacao]
    salvar_extrato(df)
    st.warning("Item apagado!")
    st.rerun()

def calcular_saldo(nome):
    df = carregar_extrato()
    if df.empty: return 0
    saldo = df[df['Nome'] == nome]['Pontos'].sum()
    return int(saldo)

# --- LOGIN ---
with st.sidebar:
    st.header("🔒 Área dos Pais")
    senha_digitada = st.text_input("Senha:", type="password")
    modo_admin = (senha_digitada == SENHA_PAIS)
    if modo_admin:
        st.success("Modo Edição ATIVO")

# --- SELEÇÃO ---
col_btn1, col_btn2 = st.columns(2)
estilo_m = "primary" if st.session_state['crianca_ativa'] == 'Mateus' else "secondary"
if col_btn1.button("👦 MATEUS", type=estilo_m, use_container_width=True):
    st.session_state['crianca_ativa'] = 'Mateus'
    st.rerun()

estilo_l = "primary" if st.session_state['crianca_ativa'] == 'Luísa' else "secondary"
if col_btn2.button("👧 LUÍSA", type=estilo_l, use_container_width=True):
    st.session_state['crianca_ativa'] = 'Luísa'
    st.rerun()

# --- PAINEL ---
crianca = st.session_state['crianca_ativa']
saldo_atual = calcular_saldo(crianca)

st.title(f"Painel de {crianca}")

st.divider()
col_num, col_barra = st.columns([1, 2])
with col_num:
    st.metric("Meus Pontos", f"{saldo_atual}/{META_PONTOS}", delta=saldo_atual if saldo_atual < 0 else None)
with col_barra:
    progresso_visual = max(0.0, min(saldo_atual / META_PONTOS, 1.0))
    st.progress(progresso_visual)
    if saldo_atual < 0:
        st.caption("🔴 Em dívida!")

# --- PRÊMIO ---
if saldo_atual >= META_PONTOS:
    st.success("🎉 META ATINGIDA!")
    if modo_admin:
        if st.button(f"💰 LIBERAR PRÊMIO ({VALOR_PREMIO})", type="primary"):
            adicionar_transacao(crianca, "🏆 Resgate de Prêmio", -saldo_atual)
            st.balloons()
    else:
        st.info("Chame o Papai/Mamãe para resgatar!")

# ==========================================================
# PAINEL DE CONTROLE (ADMIN)
# ==========================================================
if modo_admin:
    st.divider()
    st.markdown("### ⚡ Adicionar Pontos")
    
    # BOTÕES RÁPIDOS
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🧹 Varreu (+10)", use_container_width=True):
            adicionar_transacao(crianca, "Varreu a casa", 10)
        if st.button("🛏️ Cama (+10)", use_container_width=True):
            adicionar_transacao(crianca, "Arrumou a cama", 10)
    with c2:
        if st.button("🍽️ Louça (+15)", use_container_width=True):
            adicionar_transacao(crianca, "Lavou a louça", 15)
        if st.button("🐶 Pet (+10)", use_container_width=True):
            adicionar_transacao(crianca, "Cuidou do animal", 10)

    # LANÇAMENTO MANUAL
    with st.expander("📝 Lançamento Manual (Ver tabela abaixo)", expanded=False):
        c_motivo, c_valor = st.columns([3, 1])
        m_txt = c_motivo.text_input("Motivo")
        m_val = c_valor.number_input("Pts", value=5, step=5)
        
        if st.button("Lançar Manual", use_container_width=True):
            if m_txt: adicionar_transacao(crianca, m_txt, m_val)

else:
    st.divider()
    st.info("🔒 Modo Visualização. Insira a senha para editar.")

# ==========================================================
# ÁREA INFERIOR (ABAS: EXTRATO E TABELA)
# ==========================================================
st.divider()
aba_extrato, aba_tabela = st.tabs(["📜 Extrato Recente", "📋 Tabela de Pontos"])

# --- ABA 1: EXTRATO ---
with aba_extrato:
    df_completo = carregar_extrato()
    if not df_completo.empty:
        df_crianca = df_completo[df_completo['Nome'] == crianca].iloc[::-1] # Inverte ordem
        
        if len(df_crianca) > 0:
            for index, row in df_crianca.iterrows():
                col_txt, col_del = st.columns([4, 1])
                sinal = "+" if row['Pontos'] > 0 else ""
                
                # Formatação visual (Verde para ganho, Vermelho para perda)
                cor = "green" if row['Pontos'] > 0 else "red"
                texto = f"**{row['Data']}** | {row['Descricao']} : :{cor}[**{sinal}{row['Pontos']}**]"
                
                col_txt.markdown(texto)
                
                if modo_admin:
                    if col_del.button("🗑️", key=row['ID']):
                        remover_transacao(row['ID'])
        else:
            st.caption("Nenhum registro para mostrar.")
    else:
        st.caption("Histórico vazio.")

# --- ABA 2: TABELA DE PONTOS (CONSULTA) ---
with aba_tabela:
    st.write("Guia oficial de pontos da casa:")
    df_ref = pd.DataFrame(TABELA_REFERENCIA)
    
    # Mostra a tabela bonita e colorida
    st.dataframe(
        df_ref, 
        use_container_width=True, 
        hide_index=True,
        column_config={
            "Categoria": st.column_config.TextColumn("Tipo", width="medium"),
            "Ação": st.column_config.TextColumn("Tarefa / Comportamento", width="large"),
            "Pontos": st.column_config.TextColumn("Valor", width="small"),
        }
    )
    st.caption("* Valores podem mudar dependendo da dificuldade ou gravidade.")