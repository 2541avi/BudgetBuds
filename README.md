# Budget buds - Local Personal Finance Manager 💰

A complete personal finance management application built with Flask, SQLAlchemy, and modern web technologies. This is a local, self-hosted app with core functionalities for personal finance management.

## 🌟 Features

### 📊 **Dashboard & Overview**
- Real-time financial KPI tracking
- Monthly income, expenses, and savings overview
- Financial health status indicators
- Interactive charts and visualizations

### 💵 **Income & Expense Management**
- Monthly income tracking with validation
- Categorized expense management:
  - **Necessities**: Rent, EMI/Loans, Utilities
  - **Food**: Groceries, Dining Out
  - **Entertainment & Leisure**: Entertainment
  - **Others**: Miscellaneous expenses
- Real-time percentage calculations

### 📈 **Multiple Budgeting Methods**
- **50-30-20 Rule**: 50% needs, 30% wants, 20% savings
- **70-20-10 Rule**: 70% needs, 20% savings, 10% leisure/debt
- **Zero-Based Budgeting**: Every rupee assigned to categories
- Visual allocation breakdowns

### 💳 **Debt Tracking System**
- Comprehensive debt management
- Interest rate and payment tracking
- Payment history and progress visualization
- Multiple debt payoff strategies support

### 🎯 **Savings Goals & Calculator**
- **Compound Interest Calculator**: Investment growth projections
- **Time-to-Goal Calculator**: Months needed to reach targets
- **Monthly Savings Calculator**: Required savings amounts
- **Savings Goals Management**: Track multiple financial goals

### 📈 **Financial History & Analysis**
- Income and expense trend analysis
- Savings rate tracking over time
- Budget method usage patterns
- Financial health insights and recommendations

## 🛠️ **Technology Stack**

- **Backend**: Python Flask
- **Database**: SQLAlchemy with SQLite (PostgreSQL support ready)
- **Frontend**: Bootstrap 5, Chart.js, Custom CSS
- **Data Processing**: Pandas, NumPy
- **Visualization**: Chart.js, Plotly-ready

## 🚀 **Quick Start**

### **Prerequisites**
- Python 3.8 or higher
- pip (Python package manager)

### **Installation**

1. **Clone or download the project**
   ```bash
   # If you have the files in a ZIP, extract them
   # Or copy the Budget buds folder to your desired location
   ```

2. **Navigate to the project directory**
   ```bash
   cd Budget buds
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   python setup.py
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open your browser**
   Navigate to: `http://127.0.0.1:5000`

## 📁 **Project Structure**

```
Budget buds/
├── 📄 app.py                    # Main Flask application
├── 📄 setup.py                  # Database initialization script
├── 📄 requirements.txt          # Python dependencies
├── 📄 README.md                 # This file
├── 📁 database/
│   └── 📄 models.py            # SQLAlchemy models and DB operations
├── 📁 models/
│   └── 📄 calculations.py      # Financial calculation classes
├── 📁 utils/
│   └── 📄 helpers.py           # Utility functions
├── 📁 routes/
│   └── 📄 (future route modules)
├── 📁 templates/
│   ├── 📄 base.html            # Base template with navigation
│   └── 📄 dashboard.html       # Main dashboard template
├── 📁 static/
│   ├── 📁 css/
│   │   └── 📄 style.css        # Custom styles
│   └── 📁 js/
│       └── 📄 main.js          # JavaScript functionality
```

## 💾 **Database Schema**

### **Core Tables**
- `budget_entries`: Monthly budget data (income, budget method)
- `expenses`: Detailed expense records with categories
- `debts`: Debt tracking with payment information
- `debt_payments`: Payment history for debts
- `savings_goals`: Savings goals and progress tracking

### **Key Features**
- Automatic schema creation and migration
- Data validation and constraints
- Relationship management between tables
- SQLite for simplicity, PostgreSQL upgrade path ready

## 🎨 **User Interface**

### **Design Philosophy**
- **Clean & Modern**: Bootstrap 5 based design
- **Responsive**: Works on desktop, tablet, and mobile
- **Accessible**: WCAG compliant color schemes and navigation
- **Intuitive**: User-friendly navigation and workflows

### **Key UI Components**
- **Navigation Bar**: Easy access to all features
- **KPI Cards**: Visual financial metrics display
- **Interactive Forms**: User input with validation
- **Data Tables**: Sortable, searchable data display
- **Charts & Graphs**: Visual data representation

## 🔧 **Configuration**

### **Application Settings**
Edit `app.py` to customize:
- Database connection (SQLite/PostgreSQL)
- Secret key for sessions
- Port and host settings
- Debug mode settings

### **Database Configuration**
- **Default**: SQLite (`budgetbuds.db`)
- **Production**: PostgreSQL (uncomment and configure in `app.py`)

## 📊 **Usage Guide**

### **Getting Started**
1. **Set Your Income**: Navigate to "Income & Expenses" page
2. **Add Monthly Expenses**: Categorize your regular expenses
3. **Choose Budget Method**: Select 50-30-20, 70-20-10, or Zero-Based
4. **Create Savings Goals**: Set targets for emergency fund, vacations, etc.
5. **Track Debts**: Add loans, credit cards, and monitor payments

### **Daily Usage**
- **Dashboard**: Overview of current financial status
- **Add Transactions**: Quick expense/income entry
- **Review Budget**: Check budget vs actual spending
- **Update Goals**: Track progress on savings targets
- **Payment Reminders**: Monitor debt payment schedules

## 🔒 **Security & Privacy**

### **Local Installation Benefits**
- **Complete Data Control**: All data stored locally
- **No External Dependencies**: No cloud service required
- **Privacy Focused**: Financial data never leaves your computer
- **Offline Capable**: Works without internet connection

### **Security Features**
- Input validation and sanitization
- SQL injection prevention
- Secure session management
- No data transmission to external servers

## 🚀 **Advanced Features**

### **Financial Calculations**
- Compound interest projections
- Debt payoff calculations (Snowball & Avalanche methods)
- Savings rate analysis
- Budget variance reporting
- Financial health scoring

### **Data Analysis**
- Historical trend analysis
- Seasonal pattern detection
- Expense categorization insights
- Goal progress tracking
- Financial recommendation engine

## 🛠️ **Development**

### **Adding New Features**
1. **Models**: Add new SQLAlchemy models in `database/models.py`
2. **Business Logic**: Create calculation classes in `models/`
3. **Routes**: Add new routes in `app.py` or separate route files
4. **Templates**: Create HTML templates in `templates/`
5. **Styling**: Add CSS in `static/css/style.css`

### **Database Migrations**
- Schema changes are handled automatically
- Data backup recommended before major changes
- Use SQLAlchemy migration tools for production deployments

## 📋 **Troubleshooting**

### **Common Issues**

**Application won't start:**
- Check if port 5000 is available
- Verify all dependencies are installed
- Check Python version compatibility

**Database errors:**
- Run `python setup.py` to reinitialize
- Check file permissions for SQLite database
- Verify database file exists in project root

**Template errors:**
- Ensure all template files exist
- Check for syntax errors in HTML/Jinja2
- Verify static files are accessible

## 🔮 **Future Enhancements**

### **Planned Features**
- **Data Export**: CSV, PDF, JSON export options
- **Multi-user Support**: Family budget management
- **Bank Integration**: Automatic transaction import
- **Mobile App**: React Native companion app
- **Advanced Analytics**: Machine learning insights
- **Investment Tracking**: Portfolio management

### **Technical Improvements**
- **REST API**: API-first architecture
- **Testing Suite**: Comprehensive test coverage
- **Docker Support**: Containerized deployment
- **Multi-database**: MySQL, PostgreSQL support
- **Caching**: Redis for performance optimization

## 📄 **License**

This project is a personal finance management application for educational and personal use.

## 🤝 **Contributing**

This is a local recreation project. For the original PocketProsper:
- Report issues to the original project maintainers
- Contribute to the original codebase
- Follow the original project's contribution guidelines

## 📞 **Support**

For support with this local version:
- Review the troubleshooting section
- Check the code comments for implementation details
- Modify the code to suit your specific needs

---

**💡 Tip**: This app gives you complete control over your financial data with core functionalities for personal finance management.