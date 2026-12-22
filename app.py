import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------



st.set_page_config(
    page_title="Children & Young People Service Directory",
    layout="wide"
)



# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------



@st.cache_data
def load_data():
    return pd.read_excel("services.xlsx")



df = load_data()



# --------------------------------------------------
# CLEAN DATA
# --------------------------------------------------



df["Min age"] = pd.to_numeric(df["Min age"], errors="coerce")
df["Max age"] = pd.to_numeric(df["Max age"], errors="coerce")



# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------



st.sidebar.header("Find Services")



# Service Type



service_types = sorted(
    df["Type of Service"]
    .dropna()
    .astype(str)
    .unique()
)



selected_types = st.sidebar.multiselect(
    "Type of Service",
    service_types,
    default=[]
)



# ICS



ics_list = sorted(
    df["Location / ICS"]
    .dropna()
    .astype(str)
    .unique()
)



selected_ics = st.sidebar.multiselect(
    "Location / ICS",
    ics_list,
    default=[]
)



# Age



selected_age = st.sidebar.selectbox(
    "Age",
    ["All Ages"] + list(range(0, 26))
)



# Search



search_text = st.sidebar.text_input(
    "Search Service Name"
)



# --------------------------------------------------
# FILTERING
# --------------------------------------------------



filtered = df.copy()



# Service type



if selected_types:
    filtered = filtered[
        filtered["Type of Service"]
        .isin(selected_types)
    ]



# ICS



if selected_ics:
    filtered = filtered[
        filtered["Location / ICS"]
        .isin(selected_ics)
    ]




# Age filter



if selected_age != "All Ages":

    filtered = filtered[
        (filtered["Min age"] <= selected_age)
        &
        (filtered["Max age"] >= selected_age)
    ]



# Search



if search_text:
    filtered = filtered[
        filtered["Service Name"]
        .str.contains(
            search_text,
            case=False,
            na=False
        )
    ]



# --------------------------------------------------
# HEADER
# --------------------------------------------------



st.title("Children & Young People Service Directory")



st.markdown(
    f"### {len(filtered)} services found"
)



# --------------------------------------------------
# MAP
# --------------------------------------------------



map_data = filtered.dropna(
    subset=["Latitude", "Longitude"]
)



if not map_data.empty:



    fig = px.scatter_map(
        map_data,
        lat="Latitude",
        lon="Longitude",
        hover_name="Service Name",
        hover_data=[
            "Provider Organisation",
            "Type of Service",
            "Website Links"
        ],
        zoom=8,
        height=650
    )
    
    center_lat = map_data["Latitude"].mean()
    center_lon = map_data["Longitude"].mean()



    fig.update_layout(
        map=dict(
            center=dict(
                lat=center_lat,
                lon=center_lon
            ),
            zoom=7
        )
    )
    fig.update_layout(
        map=dict(
            style="open-street-map"
        ),
        margin=dict(
            l=0,
            r=0,
            t=0,
            b=0
        )
    )
    fig.update_traces(
        marker=dict(
            color="red",
            size=12
        )
        )


    st.plotly_chart(
        fig,
        width="stretch"
    )



# --------------------------------------------------
# SERVICE CARDS
# --------------------------------------------------



st.subheader("Services")



for _, row in filtered.iterrows():



    with st.expander(row["Service Name"]):



        st.markdown(
            f"""
            **Provider:** {row['Provider Organisation']}



            **Type:** {row['Type of Service']}



            **Location / ICS:** {row['Location / ICS']}



            **Local Authority:** {row['Local Authority']}



            **Age Range:** {row['Min age']} - {row['Max age']}
            """
        )



        if pd.notna(row["Website Links"]):



            st.markdown(
                f"[Visit Website]({row['Website Links']})"
            )



        if pd.notna(
            row["Postal Address of Service / Organisation"]
        ):
            st.write(
                row["Postal Address of Service / Organisation"]
            )



# --------------------------------------------------
# TABLE VIEW
# --------------------------------------------------



st.subheader("Directory Table")



display = filtered[
    [
        "Service Name",
        "Provider Organisation",
        "Type of Service",
        "Location / ICS",
        "Website Links",
        "Do you have a Transition Lead?",
        "Please share Transition Lead contact name and email address",
    ]
]



st.dataframe(
    display,
    width= "stretch"
)