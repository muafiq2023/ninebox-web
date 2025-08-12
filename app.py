import streamlit as st
import pandas as pd
import plotly.express as px
import io

st.set_page_config(page_title="Nine Box Grid", layout="wide")

st.title("📦 Nine Box Grid — Web App")
st.markdown("""Upload a CSV or Excel file with columns: **Nama**, **Performance**, **Potential** (scores 1-5).
The app will compute the Nine Box (1-9) and show an interactive chart and downloadable results.""")

uploaded = st.file_uploader("Upload CSV or Excel", type=["csv","xlsx"])

def nine_box(perf, pot):
    try:
        p = float(perf); t = float(pot)
    except:
        return None
    if t <= 2 and p <= 2:
        return 1
    elif t <= 2 and p <= 4:
        return 2
    elif t <= 2 and p >= 5:
        return 3
    elif t <= 4 and p <= 2:
        return 4
    elif t <= 4 and p <= 4:
        return 5
    elif t <= 4 and p >= 5:
        return 6
    elif t >= 5 and p <= 2:
        return 7
    elif t >= 5 and p <= 4:
        return 8
    elif t >= 5 and p >= 5:
        return 9
    return None

if uploaded is None:
    st.info("You can try the sample data or upload your own file.")
    if st.button("Load sample data"):
        df = pd.read_csv("sample_data.csv")
    else:
        st.stop()
else:
    try:
        if uploaded.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded)
        else:
            df = pd.read_excel(uploaded)
    except Exception as e:
        st.error(f"Failed to read file: {e}")
        st.stop()

required_cols = ["Nama","Performance","Potential"]
if not all(col in df.columns for col in required_cols):
    st.error(f"File must contain columns: {required_cols}. Found: {list(df.columns)}")
    st.stop()

# compute categories and box
df = df.copy()
df["Performance"] = pd.to_numeric(df["Performance"], errors="coerce")
df["Potential"] = pd.to_numeric(df["Potential"], errors="coerce")
df["Kotak"] = df.apply(lambda r: nine_box(r["Performance"], r["Potential"]), axis=1)
df["Perf_Kategori"] = df["Performance"].apply(lambda x: "Rendah" if x<=2 else ("Sedang" if x<=4 else "Tinggi"))
df["Pot_Kategori"] = df["Potential"].apply(lambda x: "Rendah" if x<=2 else ("Sedang" if x<=4 else "Tinggi"))

st.subheader("Hasil Tabel")
st.dataframe(df, use_container_width=True)

st.subheader("Nine Box Grid (interaktif)")
fig = px.scatter(df, x="Performance", y="Potential", color="Kotak", hover_name="Nama",
                 color_continuous_scale=px.colors.sequential.Viridis, range_x=[0.5,5.5], range_y=[0.5,5.5])
fig.update_traces(textposition="top center", marker=dict(size=12))
# add grid lines and labels for 3x3
fig.update_xaxes(dtick=1, tick0=1)
fig.update_yaxes(dtick=1, tick0=1)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Download results")
toformat = st.radio("Format download:", ("CSV","Excel"))
buf = None
if toformat == "CSV":
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("💾 Download CSV", data=csv, file_name="ninebox_result.csv", mime="text/csv")
else:
    try:
        import openpyxl
        from io import BytesIO
        output = BytesIO()
        df.to_excel(output, index=False)
        st.download_button("💾 Download Excel", data=output.getvalue(), file_name="ninebox_result.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as e:
        st.error("Excel download requires openpyxl installed on the server.")