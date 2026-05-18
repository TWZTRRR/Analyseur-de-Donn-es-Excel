import streamlit as st
import pandas as pd
import plotly.express as px
import io

# ─── Configuration de la page ────────────────────────────────────────────────
st.set_page_config(
    page_title="Analyseur de Données Excel",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Analyseur de Données Excel")
st.markdown("---")

# ─── 1. UPLOAD DU FICHIER ────────────────────────────────────────────────────
st.header("📁 1. Chargement du fichier")

uploaded_file = st.file_uploader(
    "Téléversez votre fichier Excel (.xlsx)",
    type=["xlsx"]
)

if uploaded_file is not None:
    # ─── 2. LECTURE AVEC PANDAS ──────────────────────────────────────────────
    df = pd.read_excel(uploaded_file)
    st.success(f"✅ Fichier chargé avec succès : {uploaded_file.name}")

    # ─── 3. AFFICHAGE DU DATAFRAME ───────────────────────────────────────────
    st.markdown("---")
    st.header("📋 2. Aperçu des données")
    st.write(f"**{df.shape[0]} lignes** et **{df.shape[1]} colonnes**")
    st.dataframe(df, use_container_width=True)

    # ─── 4. FILTRAGE DYNAMIQUE ───────────────────────────────────────────────
    st.markdown("---")
    st.header("🔍 3. Filtrage des données")

    col1, col2 = st.columns(2)

    with col1:
        colonne_filtre = st.selectbox(
            "Choisir une colonne à filtrer :",
            df.columns.tolist()
        )

    with col2:
        valeurs_uniques = df[colonne_filtre].unique().tolist()
        valeurs_selectionnees = st.multiselect(
            f"Valeurs pour '{colonne_filtre}' :",
            valeurs_uniques,
            default=valeurs_uniques
        )

    # Appliquer le filtre
    if valeurs_selectionnees:
        df_filtre = df[df[colonne_filtre].isin(valeurs_selectionnees)]
    else:
        df_filtre = df.copy()

    st.write(f"**{df_filtre.shape[0]} enregistrement(s) après filtrage**")
    st.dataframe(df_filtre, use_container_width=True)

    # ─── 5. STATISTIQUES DESCRIPTIVES ───────────────────────────────────────
    st.markdown("---")
    st.header("📈 4. Statistiques descriptives")

    # Colonnes numériques uniquement
    cols_numeriques = df_filtre.select_dtypes(include="number").columns.tolist()
    col_stat = st.selectbox("Choisir une colonne numérique :", cols_numeriques)

    col_a, col_b, col_c, col_d = st.columns(4)
    col_a.metric("📊 Moyenne", f"{df_filtre[col_stat].mean():.2f}")
    col_b.metric("🔼 Maximum", f"{df_filtre[col_stat].max():.2f}")
    col_c.metric("🔽 Minimum", f"{df_filtre[col_stat].min():.2f}")
    col_d.metric("📐 Écart-type", f"{df_filtre[col_stat].std():.2f}")

    with st.expander("📄 Statistiques complètes (describe)"):
        st.dataframe(df_filtre[cols_numeriques].describe(), use_container_width=True)

    # ─── 6. GRAPHIQUES ───────────────────────────────────────────────────────
    st.markdown("---")
    st.header("📉 5. Visualisations")

    tab1, tab2, tab3 = st.tabs(["📊 Barres", "📈 Histogramme", "📉 Courbe"])

    with tab1:
        st.subheader("Graphique en barres")
        col_x = st.selectbox("Axe X (catégorie) :", df_filtre.columns, key="bar_x")
        col_y = st.selectbox("Axe Y (valeur) :", cols_numeriques, key="bar_y")
        fig_bar = px.bar(
            df_filtre, x=col_x, y=col_y,
            color=col_x, title=f"{col_y} par {col_x}",
            text_auto=True
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with tab2:
        st.subheader("Histogramme")
        col_hist = st.selectbox("Colonne :", cols_numeriques, key="hist")
        fig_hist = px.histogram(
            df_filtre, x=col_hist,
            title=f"Distribution de {col_hist}",
            nbins=10, color_discrete_sequence=["#636EFA"]
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with tab3:
        st.subheader("Courbe")
        col_line_x = st.selectbox("Axe X :", df_filtre.columns, key="line_x")
        col_line_y = st.selectbox("Axe Y :", cols_numeriques, key="line_y")
        fig_line = px.line(
            df_filtre.sort_values(col_line_x),
            x=col_line_x, y=col_line_y,
            title=f"Évolution de {col_line_y} selon {col_line_x}",
            markers=True
        )
        st.plotly_chart(fig_line, use_container_width=True)

    # ─── 7. EXPORT DES RÉSULTATS FILTRÉS ────────────────────────────────────
    st.markdown("---")
    st.header("💾 6. Export des données filtrées")

    # Export Excel
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        df_filtre.to_excel(writer, index=False, sheet_name="Résultats")
    buffer.seek(0)

    st.download_button(
        label="⬇️ Télécharger les données filtrées (.xlsx)",
        data=buffer,
        file_name="resultats_filtres.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    # Export CSV
    csv = df_filtre.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Télécharger en CSV",
        data=csv,
        file_name="resultats_filtres.csv",
        mime="text/csv"
    )

else:
    st.info("👆 Veuillez téléverser un fichier Excel pour commencer.")