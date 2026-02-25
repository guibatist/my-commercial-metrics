import pandas as pd
import os
import plotly.express as px
import json
import plotly

def load_data():
    """Carrega o Excel, limpa nomes e calcula o TCV (Total Contract Value)."""
    file_path = os.path.join('data', 'crm_data.xlsx')
    
    if not os.path.exists(file_path):
        print("ERRO: Arquivo crm_data.xlsx não encontrado na pasta data.")
        return pd.DataFrame()

    try:
        # Leitura do Excel
        df = pd.read_excel(file_path, engine='openpyxl')
        
        # Limpeza de colunas (remove espaços extras)
        df.columns = df.columns.str.strip()
        
        # Tratamento da coluna Fase
        if 'Fase' in df.columns:
            df['Fase'] = df['Fase'].astype(str).str.strip()
            # Remove linhas inválidas
            df = df[df['Fase'].notna() & (df['Fase'].str.lower() != 'nan') & (df['Fase'] != '')]

        # Conversão de números e preenchimento de nulos
        if 'Valor' in df.columns:
            df['Valor'] = pd.to_numeric(df['Valor'], errors='coerce').fillna(0)
        
        if 'Termo (Meses)' in df.columns:
            df['Termo (Meses)'] = pd.to_numeric(df['Termo (Meses)'], errors='coerce').fillna(1)

        # Cálculo do TCV (Valor Total do Contrato)
        # TCV = Valor Mensal * (Meses / 12) para anualizar ou refletir o contrato total
        df['TCV'] = df['Valor'] * (df['Termo (Meses)'] / 12)
        
        # Tratamento de Datas para o gráfico de linha
        if 'Data da última modificação' in df.columns:
            df['Data da última modificação'] = pd.to_datetime(df['Data da última modificação'], errors='coerce')
            
        return df
    except Exception as e:
        print(f"Erro crítico no processamento: {e}")
        return pd.DataFrame()

def formata_grana(valor):
    """Transforma números grandes em formatos legíveis (R$ 1.2M, R$ 500K)."""
    if valor >= 1_000_000: return f"R$ {valor/1_000_000:.1f}M"
    if valor >= 1_000: return f"R$ {valor/1_000:.0f}K"
    return f"R$ {valor:.0f}"

def apply_dark_layout(fig, title):
    """Padroniza o visual dark para todos os gráficos do Plotly."""
    fig.update_layout(
        title=title,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', size=12),
        margin=dict(t=50, l=40, r=40, b=40),
        template='plotly_dark'
    )
    return fig

def create_pipeline_chart(df):
    """Gráfico de Barras: Soma de TCV por Fase."""
    if df.empty or 'Fase' not in df.columns: return None
    df_sum = df.groupby('Fase')['TCV'].sum().reset_index().sort_values('TCV', ascending=False)
    
    fig = px.bar(df_sum, x='Fase', y='TCV', text=df_sum['TCV'].apply(formata_grana),
                 color='Fase', color_discrete_sequence=px.colors.sequential.Reds_r)
    fig.update_traces(textposition='outside', showlegend=False)
    return json.dumps(apply_dark_layout(fig, "Impacto Financeiro por Status (TCV)"), cls=plotly.utils.PlotlyJSONEncoder)

def create_donut_chart(df):
    """Gráfico de Rosca: Volume de deals (A sua versão corrigida)."""
    if df.empty or 'Fase' not in df.columns: return None
    # Deixando o Plotly contar a frequência sozinho para precisão total
    fig = px.pie(df, names='Fase', hole=0.6, color_discrete_sequence=px.colors.qualitative.Pastel)
    fig.update_traces(texttemplate='%{percent:.1%} <br>%{label}', textposition='outside')
    return json.dumps(apply_dark_layout(fig, "Distribuição por Volume de Deals"), cls=plotly.utils.PlotlyJSONEncoder)

def create_timeline_chart(df):
    """Gráfico de Linha: Evolução das perdas no tempo."""
    if df.empty or 'Data da última modificação' not in df.columns: return None
    df_time = df.copy().dropna(subset=['Data da última modificação'])
    df_time['Mes'] = df_time['Data da última modificação'].dt.strftime('%Y-%m')
    df_g = df_time.groupby('Mes')['TCV'].sum().reset_index().sort_values('Mes')
    
    fig = px.line(df_g, x='Mes', y='TCV', markers=True)
    fig.update_traces(line_color='#ef4444')
    return json.dumps(apply_dark_layout(fig, "Histórico de Perdas no Tempo"), cls=plotly.utils.PlotlyJSONEncoder)

def create_ranking_chart(df):
    """Gráfico de Ranking (Funil): Ranking financeiro das maiores perdas."""
    if df.empty: return None
    df_r = df.groupby('Fase')['TCV'].sum().reset_index().sort_values('TCV', ascending=True)
    fig = px.bar(df_r, y='Fase', x='TCV', orientation='h', 
                 color='TCV', color_continuous_scale='Reds',
                 text=df_r['TCV'].apply(formata_grana))
    fig.update_traces(textposition='outside')
    fig.update_layout(coloraxis_showscale=False)
    return json.dumps(apply_dark_layout(fig, "Ranking de Perda Financeira"), cls=plotly.utils.PlotlyJSONEncoder)