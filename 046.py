import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings("ignore")

# KONFIGURASI HALAMAN
st.set_page_config(
    page_title="SPK AHP - Kualitas Tanah",
    page_icon="🌱",
    layout="wide"
)

# CSS STYLE
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"]{
    font-family: 'Poppins', sans-serif;
}
.main{
    background-color:#f5f5f5;
}

[data-testid="stSidebar"]{
    background: linear-gradient(180deg,#16351f,#234f2d);
}
[data-testid="stSidebar"] *{
    color:white;
}
.main-title{
    font-size:52px;
    font-weight:700;
    color:#2d2d3a;
    margin-bottom:15px;
}
.description{
    font-size:20px;
    color:#4a4a4a;
    line-height:1.8;
    margin-bottom:25px;
}
.card{
    background:white;
    padding:25px;
    border-radius:14px;
    border:1px solid #e5e5e5;
    text-align:center;
    box-shadow:0 2px 10px rgba(0,0,0,0.03);
}
.card-number{
    font-size:38px;
    font-weight:700;
    color:#2e6b3f;
}
.card-label{
    font-size:16px;
    color:#666;
}
.section-title{
    font-size:36px;
    font-weight:700;
    margin-top:40px;
    margin-bottom:20px;
    color:#2d2d3a;
}
.profile-card{
    background:white;
    padding:25px;
    border-radius:14px;
    border:1px solid #e5e5e5;
    text-align:center;
}
.profile-name{
    font-size:24px;
    font-weight:600;
    color:#2d2d3a;
}
.profile-info{
    color:#666;
    font-size:16px;
}
.stButton > button{
    background:#2e6b3f;
    color:white;
    border:none;
    border-radius:10px;
    padding:10px 20px;
    font-weight:600;
}
</style>
""", unsafe_allow_html=True)

# DATA KRITERIA
criteria = ["N", "P", "K", "pH", "EC", "OC"]

criteria_name = {
    "N": "Nitrogen",
    "P": "Fosfor",
    "K": "Kalium",
    "pH": "Keasaman Tanah",
    "EC": "Konduktivitas",
    "OC": "Karbon Organik"
}
criteria_type = {
    "N": "benefit",
    "P": "benefit",
    "K": "benefit",
    "pH": "benefit",
    "EC": "cost",
    "OC": "benefit"
}
RI = {
    1:0,
    2:0,
    3:0.58,
    4:0.90,
    5:1.12,
    6:1.24
}

# LOAD DATASET
@st.cache_data
def load_dataset():

    data = pd.read_csv("dataset.csv")
    data.index = [f"Sampel-{i+1}" for i in range(len(data))]
    return data

df = load_dataset()

# AHP
def build_pairwise_matrix(weight_input, selected_criteria):

    size = len(selected_criteria)
    matrix = np.ones((size, size))

    for i in range(size):
        for j in range(size):
            if i < j:
                c1 = selected_criteria[i]
                c2 = selected_criteria[j]
                value = round(weight_input[c1] / weight_input[c2])
                value = max(1, min(9, value))
                if weight_input[c1] >= weight_input[c2]:
                    matrix[i][j] = value
                    matrix[j][i] = 1 / value
                else:
                    matrix[j][i] = value
                    matrix[i][j] = 1 / value
    return matrix

def calculate_weights(matrix):
    normalized_matrix = matrix / matrix.sum(axis=0)
    weights = normalized_matrix.mean(axis=1)
    return weights

def consistency_ratio(matrix, weights):
    n = matrix.shape[0]
    lambda_max = np.mean((matrix @ weights) / weights)
    ci = (lambda_max - n) / (n - 1)
    ri = RI.get(n, 1.24)
    cr = ci / ri if ri != 0 else 0

    return ci, cr, lambda_max


def calculate_score(data, weights, selected_criteria):
    scores = np.zeros(len(data))
    for i, criterion in enumerate(selected_criteria):
        values = data[criterion].astype(float)
        min_value = values.min()
        max_value = values.max()

        if max_value == min_value:
            normalized = np.ones(len(values))
        else:
            if criteria_type[criterion] == "benefit":
                normalized = (
                    (values - min_value)
                    /
                    (max_value - min_value)
                )
            else:
                normalized = (
                    (max_value - values)
                    /
                    (max_value - min_value)
                )
        scores += weights[i] * normalized

    return scores

# SIDEBAR
with st.sidebar:
    st.markdown("## 🌱 SPK AHP")
    st.markdown("### Kualitas Tanah")
    menu = st.radio(
        "Menu",
        [
            "Beranda",
            "Dataset",
            "Perhitungan AHP",
            "Ranking",
            "Visualisasi"
        ]
    )

# HALAMAN BERANDA
if menu == "Beranda":
    st.markdown("""
    <div class='main-title'>
        Sistem Pendukung Keputusan Penentuan Kualitas Tanah Menggunakan Metode AHP
    </div>
    <div class='description'>
        Aplikasi ini menggunakan metode
        <b>Analytical Hierarchy Process (AHP)</b>
        untuk membantu menentukan kualitas tanah terbaik
        untuk pertanian.
    </div>
    """, unsafe_allow_html=True)

    # CARD
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class='card'>
            <div class='card-number'>{len(df)}</div>
            <div class='card-label'>Sampel</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class='card'>
            <div class='card-number'>{len(criteria)}</div>
            <div class='card-label'>Kriteria</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class='card'>
            <div class='card-number'>AHP</div>
            <div class='card-label'>Metode</div>
        </div>
        """, unsafe_allow_html=True)

    # KRITERIA
    st.markdown("""
    <div class='section-title'>
        Kriteria yang Digunakan
    </div>
    """, unsafe_allow_html=True)
    criteria_table = pd.DataFrame({

        "Kriteria":[
            "Nitrogen (N)",
            "Fosfor (P)",
            "Kalium (K)",
            "Keasaman (pH)",
            "Konduktivitas (EC)",
            "Karbon Organik (OC)"
        ],
        "Jenis":[
            "Benefit",
            "Benefit",
            "Benefit",
            "Benefit",
            "Cost",
            "Benefit"
        ],
        "Keterangan":[
            "Nitrogen tinggi mendukung pertumbuhan tanaman",
            "Fosfor penting untuk perkembangan akar",
            "Kalium meningkatkan ketahanan tanaman",
            "pH seimbang mendukung penyerapan nutrisi",
            "Konduktivitas terlalu tinggi merusak tanaman",
            "Karbon organik tinggi menunjukkan kesuburan tanah"
        ]
    })
    st.dataframe(
        criteria_table,
        use_container_width=True,
        hide_index=True
    )

    # KELOMPOK
    st.markdown("""
    <div class='section-title'>
        Kelompok
    </div>
    """, unsafe_allow_html=True)
    member1, member2 = st.columns(2)

    with member1:

        st.markdown("""
        <div class='profile-card'>
                👤 Nurjelita Sukmawati 123240046 Teknik Informatika
        </div>
        """, unsafe_allow_html=True)
    with member2:
        st.markdown("""
        <div class='profile-card'>
                👤 Amalya Kumalasari 123240198 Teknik Informatika
        </div>
        """, unsafe_allow_html=True)

# DATASET
elif menu == "Dataset":
    st.title("Dataset Kualitas Tanah")
    st.dataframe(
        df,
        use_container_width=True
    )

    st.markdown("## Normalisasi Data")
    st.dataframe(
        df[criteria].describe().round(2),
        use_container_width=True
    )

# PERHITUNGAN AHP
elif menu == "Perhitungan AHP":

    st.title("Perhitungan AHP")
    selected_criteria = st.multiselect(
        "Pilih Kriteria",
        criteria,
        default=criteria
    )
    if len(selected_criteria) < 3:
        st.warning("Minimal pilih 3 kriteria")
        st.stop()
    st.markdown("## Input Bobot Kriteria")

    weight_input = {}

    col1, col2, col3 = st.columns(3)
    for i, c in enumerate(selected_criteria):
        with [col1, col2, col3][i % 3]:
            weight_input[c] = st.slider(
                f"{criteria_name[c]} ({c})",
                1,
                9,
                5
            )

    process = st.button("Proses AHP")

    if process:

        pairwise_matrix = build_pairwise_matrix(
            weight_input,
            selected_criteria
        )

        weights = calculate_weights(pairwise_matrix)

        ci, cr, lambda_max = consistency_ratio(
            pairwise_matrix,
            weights
        )
        st.markdown("## Matriks Perbandingan")
        matrix_df = pd.DataFrame(
            pairwise_matrix,
            index=selected_criteria,
            columns=selected_criteria
        )
        st.dataframe(matrix_df)
        st.markdown("## Bobot Prioritas")
        weight_df = pd.DataFrame({
            "Kriteria": selected_criteria,
            "Bobot": np.round(weights, 4)
        })

        st.dataframe(weight_df)
        st.markdown("## Konsistensi")
        st.write(f"Lambda Max : {lambda_max:.4f}")
        st.write(f"CI : {ci:.4f}")
        st.write(f"CR : {cr:.4f}")

        if cr <= 0.1:

            st.success("Matriks Konsisten")

        else:

            st.error("Matriks Tidak Konsisten")

        # Ranking
        result = df.copy()

        result["Skor AHP"] = calculate_score(
            df,
            weights,
            selected_criteria
        )

        result = result.sort_values(
            by="Skor AHP",
            ascending=False
        )

        result.insert(
            0,
            "Ranking",
            range(1, len(result) + 1)
        )

        st.session_state["result"] = result
        st.session_state["weights"] = weights
        st.session_state["criteria"] = selected_criteria

        st.success("Perhitungan selesai")
# RANKING
elif menu == "Ranking":

    st.title("🏆 Ranking Kualitas Tanah")
    if "result" not in st.session_state:
        st.warning("Silakan lakukan perhitungan AHP terlebih dahulu")
    else:

        result = st.session_state["result"]

        # TOP 3
        top3 = result.head(3)

        col1, col2, col3 = st.columns(3)
        medals = ["🥇", "🥈", "🥉"]

        for i, col in enumerate([col1, col2, col3]):
            row = top3.iloc[i]
            with col:
                st.metric(
                    label=f"{medals[i]} {row.name}",
                    value=f"{row['Skor AHP']:.4f}"
                )

        st.divider()

        st.subheader("📋 Tabel Ranking Lengkap")
        display_df = result.copy()
        numeric_cols = [
            "N",
            "P",
            "K",
            "pH",
            "EC",
            "OC",
            "Skor AHP"
        ]
        for col in numeric_cols:
            if col in display_df.columns:
                display_df[col] = (
                    display_df[col]
                    .astype(float)
                    .round(4)
                )
        st.dataframe(
            display_df,
            use_container_width=True,
            height=500
        )

# VISUALISASI
elif menu == "Visualisasi":
    st.title("Visualisasi Hasil")
    if "result" not in st.session_state:
        st.warning("Silakan lakukan perhitungan AHP terlebih dahulu")
    else:
        result = st.session_state["result"]
        weights = st.session_state["weights"]
        selected_criteria = st.session_state["criteria"]

        # GRAFIK BOBOT
        st.markdown("## Bobot Kriteria")

        fig1, ax1 = plt.subplots(figsize=(8,4))

        ax1.bar(
            selected_criteria,
            weights,
            color="#2e6b3f"
        )
        ax1.set_title("Bobot Prioritas")

        st.pyplot(fig1)

        # TOP 20
        st.markdown("## Top 20 Sampel")
        top20 = result.head(20)
        fig2, ax2 = plt.subplots(figsize=(10,6))

        ax2.barh(
            top20.index,
            top20["Skor AHP"],
            color="#7fbf7f"
        )
        ax2.invert_yaxis()

        ax2.set_title("20 Sampel Terbaik")

        st.pyplot(fig2)

        # DISTRIBUSI
        st.markdown("## Distribusi Skor")

        fig3, ax3 = plt.subplots(figsize=(10,4))
        ax3.hist(
            result["Skor AHP"],
            bins=25,
            color="#2e6b3f",
            edgecolor="white"
        )
        ax3.set_title("Distribusi Skor AHP")

        st.pyplot(fig3)