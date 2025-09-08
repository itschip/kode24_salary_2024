import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import json
from typing import Dict, List, Tuple
import seaborn as sns
import matplotlib.pyplot as plt

# Page configuration
st.set_page_config(
    page_title="Norwegian IT Salary Dashboard 2024",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .filter-header {
        font-size: 1.2rem;
        font-weight: bold;
        color: #262730;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and preprocess the salary data"""
    try:
        with open('kode_24_salary.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        df = pd.DataFrame(data)
        
        # Clean and preprocess data
        df.columns = ['gender', 'education_years', 'experience_years', 'location', 
                     'job_type', 'field', 'salary', 'includes_bonus', 'includes_commission']
        
        # Convert boolean columns
        df['includes_bonus'] = df['includes_bonus'].astype(bool)
        df['includes_commission'] = df['includes_commission'].astype(bool)
        
        # Create derived columns
        df['total_compensation_type'] = df.apply(
            lambda x: 'Base + Bonus + Commission' if x['includes_bonus'] and x['includes_commission']
            else 'Base + Bonus' if x['includes_bonus']
            else 'Base + Commission' if x['includes_commission']
            else 'Base Salary Only', axis=1
        )
        
        # Create experience categories
        df['experience_category'] = pd.cut(df['experience_years'], 
                                         bins=[0, 2, 5, 10, 15, 100], 
                                         labels=['0-2 years', '3-5 years', '6-10 years', '11-15 years', '15+ years'],
                                         include_lowest=True)
        
        # Create education categories
        df['education_category'] = pd.cut(df['education_years'], 
                                        bins=[0, 3, 5, 7, 100], 
                                        labels=['0-3 years', '4-5 years', '6-7 years', '8+ years'],
                                        include_lowest=True)
        
        return df
    except FileNotFoundError:
        st.error("Could not find kode_24_salary.json file. Please make sure it's in the same directory as this script.")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()

def create_filters(df: pd.DataFrame) -> Dict:
    """Create sidebar filters and return filtered dataframe"""
    st.sidebar.markdown('<div class="filter-header">🔍 Filters</div>', unsafe_allow_html=True)
    
    filters = {}
    
    # Gender filter
    gender_options = ['All'] + sorted(df['gender'].unique().tolist())
    filters['gender'] = st.sidebar.selectbox("Gender", gender_options)
    
    # Location filter
    location_options = ['All'] + sorted(df['location'].unique().tolist())
    filters['location'] = st.sidebar.selectbox("Location", location_options)
    
    # Field filter
    field_options = ['All'] + sorted(df['field'].unique().tolist())
    filters['field'] = st.sidebar.selectbox("Technical Field", field_options)
    
    # Job type filter
    job_type_options = ['All'] + sorted(df['job_type'].unique().tolist())
    filters['job_type'] = st.sidebar.selectbox("Job Type", job_type_options)
    
    # Experience range
    exp_min, exp_max = int(df['experience_years'].min()), int(df['experience_years'].max())
    filters['experience_range'] = st.sidebar.slider(
        "Years of Experience", 
        min_value=exp_min, 
        max_value=exp_max, 
        value=(exp_min, exp_max)
    )
    
    # Education range
    edu_min, edu_max = int(df['education_years'].min()), int(df['education_years'].max())
    filters['education_range'] = st.sidebar.slider(
        "Years of Education", 
        min_value=edu_min, 
        max_value=edu_max, 
        value=(edu_min, edu_max)
    )
    
    # Salary range
    sal_min, sal_max = int(df['salary'].min()), int(df['salary'].max())
    filters['salary_range'] = st.sidebar.slider(
        "Salary Range (NOK)", 
        min_value=sal_min, 
        max_value=sal_max, 
        value=(sal_min, sal_max),
        step=10000
    )
    
    # Compensation type filter
    comp_type_options = ['All'] + sorted(df['total_compensation_type'].unique().tolist())
    filters['compensation_type'] = st.sidebar.selectbox("Compensation Type", comp_type_options)
    
    return filters

def apply_filters(df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
    """Apply selected filters to the dataframe"""
    filtered_df = df.copy()
    
    if filters['gender'] != 'All':
        filtered_df = filtered_df[filtered_df['gender'] == filters['gender']]
    
    if filters['location'] != 'All':
        filtered_df = filtered_df[filtered_df['location'] == filters['location']]
    
    if filters['field'] != 'All':
        filtered_df = filtered_df[filtered_df['field'] == filters['field']]
    
    if filters['job_type'] != 'All':
        filtered_df = filtered_df[filtered_df['job_type'] == filters['job_type']]
    
    if filters['compensation_type'] != 'All':
        filtered_df = filtered_df[filtered_df['total_compensation_type'] == filters['compensation_type']]
    
    # Apply range filters
    filtered_df = filtered_df[
        (filtered_df['experience_years'] >= filters['experience_range'][0]) &
        (filtered_df['experience_years'] <= filters['experience_range'][1]) &
        (filtered_df['education_years'] >= filters['education_range'][0]) &
        (filtered_df['education_years'] <= filters['education_range'][1]) &
        (filtered_df['salary'] >= filters['salary_range'][0]) &
        (filtered_df['salary'] <= filters['salary_range'][1])
    ]
    
    return filtered_df

def display_key_metrics(df: pd.DataFrame):
    """Display key metrics in a nice layout"""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Responses", f"{len(df):,}")
    
    with col2:
        avg_salary = df['salary'].mean()
        st.metric("Average Salary", f"{avg_salary:,.0f} NOK")
    
    with col3:
        median_salary = df['salary'].median()
        st.metric("Median Salary", f"{median_salary:,.0f} NOK")
    
    with col4:
        avg_experience = df['experience_years'].mean()
        st.metric("Avg Experience", f"{avg_experience:.1f} years")
    
    with col5:
        bonus_percentage = (df['includes_bonus'].sum() / len(df)) * 100
        st.metric("With Bonus", f"{bonus_percentage:.1f}%")

def create_salary_distribution_chart(df: pd.DataFrame):
    """Create salary distribution visualization"""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Salary Distribution', 'Salary by Experience', 'Salary by Gender', 'Salary by Location'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Salary histogram
    fig.add_trace(
        go.Histogram(x=df['salary'], nbinsx=50, name="Salary Distribution", showlegend=False),
        row=1, col=1
    )
    
    # Salary vs Experience scatter
    fig.add_trace(
        go.Scatter(x=df['experience_years'], y=df['salary'], mode='markers', 
                  name="Experience vs Salary", showlegend=False, opacity=0.6),
        row=1, col=2
    )
    
    # Salary by Gender box plot
    for gender in df['gender'].unique():
        gender_data = df[df['gender'] == gender]['salary']
        fig.add_trace(
            go.Box(y=gender_data, name=gender, showlegend=False),
            row=2, col=1
        )
    
    # Salary by Location (top 10)
    location_avg = df.groupby('location')['salary'].mean().sort_values(ascending=False).head(10)
    fig.add_trace(
        go.Bar(x=location_avg.index, y=location_avg.values, showlegend=False),
        row=2, col=2
    )
    
    fig.update_layout(height=800, title_text="Salary Analysis Overview")
    fig.update_xaxes(title_text="Salary (NOK)", row=1, col=1)
    fig.update_xaxes(title_text="Experience (years)", row=1, col=2)
    fig.update_xaxes(title_text="Gender", row=2, col=1)
    fig.update_xaxes(title_text="Location", row=2, col=2, tickangle=45)
    
    return fig

def create_field_analysis(df: pd.DataFrame):
    """Create technical field analysis"""
    field_stats = df.groupby('field').agg({
        'salary': ['mean', 'median', 'count'],
        'experience_years': 'mean'
    }).round(0)
    
    field_stats.columns = ['Avg Salary', 'Median Salary', 'Count', 'Avg Experience']
    field_stats = field_stats.sort_values('Avg Salary', ascending=False)
    
    # Create visualization
    fig = px.bar(
        field_stats.reset_index(), 
        x='field', 
        y='Avg Salary',
        color='Count',
        title="Average Salary by Technical Field",
        labels={'field': 'Technical Field', 'Avg Salary': 'Average Salary (NOK)'}
    )
    fig.update_xaxes(tickangle=45)
    
    return fig, field_stats

def create_experience_education_analysis(df: pd.DataFrame):
    """Create experience vs education analysis"""
    # Create a heatmap showing average salary by experience and education categories
    pivot_table = df.pivot_table(
        values='salary', 
        index='experience_category', 
        columns='education_category', 
        aggfunc='mean'
    )
    
    fig = px.imshow(
        pivot_table.values,
        x=pivot_table.columns,
        y=pivot_table.index,
        color_continuous_scale='Viridis',
        title="Average Salary Heatmap: Experience vs Education",
        labels={'color': 'Average Salary (NOK)'}
    )
    
    # Add text annotations
    for i in range(len(pivot_table.index)):
        for j in range(len(pivot_table.columns)):
            if not pd.isna(pivot_table.iloc[i, j]):
                fig.add_annotation(
                    x=j, y=i,
                    text=f"{pivot_table.iloc[i, j]:,.0f}",
                    showarrow=False,
                    font=dict(color="white", size=10)
                )
    
    return fig

def create_job_type_comparison(df: pd.DataFrame):
    """Create job type comparison"""
    job_type_stats = df.groupby('job_type').agg({
        'salary': ['mean', 'median', 'std', 'count']
    }).round(0)
    
    job_type_stats.columns = ['Mean', 'Median', 'Std Dev', 'Count']
    job_type_stats = job_type_stats.sort_values('Mean', ascending=True)
    
    # Create box plot
    fig = px.box(
        df, 
        x='job_type', 
        y='salary',
        title="Salary Distribution by Job Type"
    )
    fig.update_xaxes(tickangle=45)
    
    return fig, job_type_stats

def create_bonus_analysis(df: pd.DataFrame):
    """Analyze the impact of bonuses and commissions"""
    col1, col2 = st.columns(2)
    
    with col1:
        # Bonus impact
        bonus_comparison = df.groupby('includes_bonus')['salary'].agg(['mean', 'median', 'count'])
        
        fig1 = px.bar(
            x=['No Bonus', 'With Bonus'],
            y=[bonus_comparison.loc[False, 'mean'], bonus_comparison.loc[True, 'mean']],
            title="Average Salary: With vs Without Bonus",
            labels={'y': 'Average Salary (NOK)', 'x': 'Bonus Status'}
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Commission impact
        commission_comparison = df.groupby('includes_commission')['salary'].agg(['mean', 'median', 'count'])
        
        fig2 = px.bar(
            x=['No Commission', 'With Commission'],
            y=[commission_comparison.loc[False, 'mean'], commission_comparison.loc[True, 'mean']],
            title="Average Salary: With vs Without Commission",
            labels={'y': 'Average Salary (NOK)', 'x': 'Commission Status'}
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # Compensation type breakdown
    comp_type_stats = df['total_compensation_type'].value_counts()
    fig3 = px.pie(
        values=comp_type_stats.values,
        names=comp_type_stats.index,
        title="Distribution of Compensation Types"
    )
    st.plotly_chart(fig3, use_container_width=True)

def create_correlation_analysis(df: pd.DataFrame):
    """Create correlation analysis"""
    # Select numeric columns for correlation
    numeric_cols = ['salary', 'experience_years', 'education_years']
    correlation_matrix = df[numeric_cols].corr()
    
    fig = px.imshow(
        correlation_matrix,
        text_auto=True,
        color_continuous_scale='RdBu',
        title="Correlation Matrix: Salary, Experience, and Education"
    )
    
    return fig

def main():
    """Main application function"""
    # Header
    st.markdown('<h1 class="main-header">🇳🇴 Norwegian IT Salary Dashboard 2024</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Load data
    df = load_data()
    if df.empty:
        st.error("No data available. Please check the data file.")
        return
    
    # Create filters
    filters = create_filters(df)
    
    # Apply filters
    filtered_df = apply_filters(df, filters)
    
    if len(filtered_df) == 0:
        st.warning("No data matches the selected filters. Please adjust your criteria.")
        return
    
    # Display key metrics
    st.markdown("## 📊 Key Metrics")
    display_key_metrics(filtered_df)
    st.markdown("---")
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📈 Overview", "💼 By Field", "🎓 Experience & Education", 
        "🏢 Job Types", "💰 Bonuses & Commissions", "🔗 Correlations"
    ])
    
    with tab1:
        st.markdown("## Salary Distribution Overview")
        fig = create_salary_distribution_chart(filtered_df)
        st.plotly_chart(fig, use_container_width=True)
        
        # Data summary table
        st.markdown("## Summary Statistics")
        summary_stats = filtered_df['salary'].describe()
        col1, col2 = st.columns(2)
        
        with col1:
            st.dataframe(summary_stats.to_frame().T.round(0))
        
        with col2:
            st.markdown("**Key Insights:**")
            st.write(f"• Salary range: {filtered_df['salary'].min():,.0f} - {filtered_df['salary'].max():,.0f} NOK")
            st.write(f"• 75th percentile: {filtered_df['salary'].quantile(0.75):,.0f} NOK")
            st.write(f"• Standard deviation: {filtered_df['salary'].std():,.0f} NOK")
    
    with tab2:
        st.markdown("## Technical Field Analysis")
        fig, field_stats = create_field_analysis(filtered_df)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### Detailed Field Statistics")
        st.dataframe(field_stats)
    
    with tab3:
        st.markdown("## Experience vs Education Analysis")
        fig = create_experience_education_analysis(filtered_df)
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Experience Categories")
            exp_stats = filtered_df.groupby('experience_category')['salary'].agg(['mean', 'count']).round(0)
            st.dataframe(exp_stats)
        
        with col2:
            st.markdown("### Education Categories")
            edu_stats = filtered_df.groupby('education_category')['salary'].agg(['mean', 'count']).round(0)
            st.dataframe(edu_stats)
    
    with tab4:
        st.markdown("## Job Type Comparison")
        fig, job_stats = create_job_type_comparison(filtered_df)
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### Job Type Statistics")
        st.dataframe(job_stats)
    
    with tab5:
        st.markdown("## Bonus and Commission Analysis")
        create_bonus_analysis(filtered_df)
    
    with tab6:
        st.markdown("## Correlation Analysis")
        fig = create_correlation_analysis(filtered_df)
        st.plotly_chart(fig, use_container_width=True)
        
        # Additional insights
        st.markdown("### Key Correlations")
        corr = filtered_df[['salary', 'experience_years', 'education_years']].corr()['salary'].sort_values(ascending=False)
        for var, corr_val in corr.items():
            if var != 'salary':
                st.write(f"• Salary vs {var.replace('_', ' ').title()}: {corr_val:.3f}")
    
    # Footer
    st.markdown("---")
    st.markdown(f"**Data Summary:** {len(filtered_df):,} records shown out of {len(df):,} total responses")
    st.markdown("*Dashboard created with Streamlit and Plotly*")

if __name__ == "__main__":
    main()
