import streamlit as st
import pandas as pd
import re
import matplotlib.pyplot as plt

st.title("Análise de Avaliação de Atendimento SAC e Secretaria")

# Upload do arquivo CSV ou Excel
uploaded_file = st.file_uploader("Carregue o arquivo (CSV ou Excel)", type=["csv", "xlsx"])

if uploaded_file:
    # Leitura da base
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.write("Pré-visualização dos dados", df.head())

    # Verificar se colunas essenciais existem
    required_columns = ["Descrição Evento", "Observação", "Data", "Segmento"]
    if not all(col in df.columns for col in required_columns):
        st.error(f"O arquivo precisa conter as colunas: {', '.join(required_columns)}")
    else:
        # Converter Data para datetime
        df["Data"] = pd.to_datetime(df["Data"], errors='coerce')

        # Seleção múltipla para filtro na coluna Descrição Evento
        filtro_evento = st.multiselect("Filtrar por Descrição Evento", options=df["Descrição Evento"].unique(), default=df["Descrição Evento"].unique())

        # Seleção múltipla para filtro por Segmento (exemplo: SAC, Secretaria)
        filtro_segmento = st.multiselect("Filtrar por Segmento", options=df["Segmento"].unique(), default=df["Segmento"].unique())

        # Filtro por intervalo de datas
        min_data = df["Data"].min()
        max_data = df["Data"].max()
        date_range = st.date_input("Selecione intervalo de datas", [min_data, max_data], min_value=min_data, max_value=max_data)

        # Aplicar filtros no DataFrame
        df_filtrado = df[
            (df["Descrição Evento"].isin(filtro_evento)) &
            (df["Segmento"].isin(filtro_segmento)) &
            (df["Data"] >= pd.to_datetime(date_range[0])) &
            (df["Data"] <= pd.to_datetime(date_range[1]))
        ]

        st.write(f"Total de registros após filtro: {len(df_filtrado)}")

        # Função para extrair números da coluna Observação
        def extrair_numero(val):
            if pd.isna(val):
                return None
            nums = re.findall(r'\d+', str(val))
            return int(nums[0]) if nums else None

        df_filtrado["Nota_Num"] = df_filtrado["Observação"].apply(extrair_numero)

        # Remover linhas sem nota numérica
        df_filtrado = df_filtrado.dropna(subset=["Nota_Num"])

        if df_filtrado.empty:
            st.warning("Nenhuma observação com nota numérica encontrada após os filtros.")
        else:
            # Calcular média das notas
            media = df_filtrado["Nota_Num"].mean()
            st.metric("Média das Notas", round(media, 2))

            # Contagem das notas 1 a 5
            contagem = df_filtrado["Nota_Num"].value_counts().reindex([1,2,3,4,5], fill_value=0).sort_index()
            st.write("Contagem de cada nota (1 a 5):")
            st.table(contagem)

            # Gráfico de barras
            fig, ax = plt.subplots()
            contagem.plot(kind="bar", ax=ax)
            ax.set_xlabel("Nota")
            ax.set_ylabel("Quantidade")
            ax.set_title("Distribuição das Notas")
            st.pyplot(fig)
