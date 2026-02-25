from flask import Flask, render_template
from processing.analyzer import (
    load_data, create_pipeline_chart, create_donut_chart, 
    create_timeline_chart, create_ranking_chart
)

app = Flask(__name__)

@app.route('/')
def index():
    df = load_data()
    
    if df.empty:
        return render_template('index.html', erro="Nenhum dado encontrado no arquivo crm_data.xlsx.")

    # KPIs Principais
    total_tcv = df['TCV'].sum()
    media_valor = df['Valor'].mean()
    qtd_opps = len(df)
    maior_deal = df['TCV'].max()

    # Preparação da Tabela de Top Deals
    top_deals = []
    top_df = df.nlargest(5, 'TCV')
    # Tenta encontrar a coluna de nome correta (ajuste conforme seu Excel)
    col_nome = 'Nome da oportunidade' if 'Nome da oportunidade' in df.columns else 'Nome do negócio'
    
    for _, row in top_df.iterrows():
        top_deals.append({
            'nome': row.get(col_nome, "N/A"),
            'fase': row.get('Fase', 'N/A'),
            'termo': int(row.get('Termo (Meses)', 12)),
            'valor': f"R$ {row.get('Valor', 0):,.2f}",
            'tcv': f"R$ {row.get('TCV', 0):,.2f}"
        })

    return render_template('index.html', 
                           total=total_tcv, 
                           media=media_valor, 
                           quantidade=qtd_opps, 
                           maior_deal=maior_deal,
                           top_deals=top_deals,
                           grafico_barra=create_pipeline_chart(df), 
                           grafico_rosca=create_donut_chart(df),
                           grafico_linha=create_timeline_chart(df), 
                           grafico_funil=create_ranking_chart(df))

if __name__ == '__main__':
    app.run(debug=True)