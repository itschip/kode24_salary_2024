# Norwegian IT Salary Dashboard 2024 🇳🇴

A comprehensive Streamlit dashboard for visualizing and analyzing Norwegian developer/IT salaries from the Kode24 salary survey.

## Features

### 🔍 Interactive Filters
- **Gender**: Filter by gender
- **Location**: Filter by Norwegian regions/cities
- **Technical Field**: Filter by specialization (AI/ML, Frontend, Backend, etc.)
- **Job Type**: Filter by employment type (in-house, consultant, freelance, etc.)
- **Experience Range**: Slider to filter by years of experience
- **Education Range**: Slider to filter by years of education
- **Salary Range**: Slider to filter by salary range
- **Compensation Type**: Filter by bonus/commission inclusion

### 📊 Comprehensive Analytics

#### Overview Tab
- Key metrics dashboard (average, median salary, etc.)
- Salary distribution histogram
- Experience vs salary scatter plot
- Gender-based salary comparison
- Top locations by average salary

#### Technical Field Analysis
- Average salary by technical specialization
- Field popularity and experience levels
- Detailed statistics table

#### Experience & Education Analysis
- Interactive heatmap showing salary by experience and education levels
- Category-based breakdowns
- Career progression insights

#### Job Type Comparison
- Salary distribution by employment type
- Box plots showing salary ranges
- Statistical comparisons

#### Bonus & Commission Analysis
- Impact of bonuses on total compensation
- Commission analysis
- Compensation type distribution

#### Correlation Analysis
- Correlation matrix between salary, experience, and education
- Key relationship insights

## Installation

1. **Clone or download** this repository
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Ensure the data file** `kode_24_salary.json` is in the same directory as `salary_dashboard.py`

2. **Run the Streamlit app**:
   ```bash
   streamlit run salary_dashboard.py
   ```

3. **Open your browser** to the URL shown in the terminal (usually `http://localhost:8501`)

## Data Structure

The application expects JSON data with the following fields:
- `kjønn`: Gender (mann/kvinne)
- `års utdanning`: Years of education
- `års erfaring`: Years of experience
- `arbeidssted`: Work location
- `jobbtype`: Job type
- `fag`: Technical field/specialization
- `lønn`: Salary in NOK
- `inkludert bonus?`: Whether bonus is included
- `inkludert provisjon?`: Whether commission is included

## Key Insights Available

- **Salary Trends**: Understand how salaries vary across different dimensions
- **Gender Pay Gap**: Analyze compensation differences by gender
- **Experience Premium**: See how experience affects compensation
- **Location Impact**: Compare salaries across Norwegian regions
- **Field Specialization**: Identify highest-paying technical fields
- **Bonus Impact**: Understand the effect of bonuses and commissions
- **Career Progression**: Track salary growth patterns

## Technical Details

- **Framework**: Streamlit
- **Visualization**: Plotly (interactive charts)
- **Data Processing**: Pandas
- **Styling**: Custom CSS for improved UI/UX
- **Performance**: Cached data loading for optimal performance

## Customization

The dashboard is highly customizable:
- Modify chart types in individual functions
- Add new analysis tabs
- Extend filtering capabilities
- Customize styling through CSS
- Add new metrics or calculations

## Requirements

- Python 3.8+
- Streamlit 1.28.0+
- Pandas 2.0.0+
- Plotly 5.15.0+
- NumPy 1.24.0+

## Data Privacy

This dashboard processes salary survey data locally - no data is sent to external servers.
