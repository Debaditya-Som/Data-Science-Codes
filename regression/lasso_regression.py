"""
Lasso Regression for Stock Index Price prediction.

Lasso adds an L1 penalty (alpha * sum(|coef|)) to the ordinary least squares
loss. This shrinks coefficients towards zero and can set unimportant ones to
exactly zero, which helps with feature selection and reduces overfitting.

This script mirrors regression.py (Simple Linear Regression) but uses
sklearn.linear_model.Lasso instead of LinearRegression.
"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sn
import statsmodels.api as sm
from sklearn.linear_model import Lasso, LinearRegression

# Load the data (path is resolved relative to this script so it can be run
# from any directory)
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock.csv")
df = pd.read_csv(DATA_PATH)

# Here we have 1 variable, same as the simple regression example.
X = df[['Interest_Rate']]
Y = df['Stock_Index_Price']

# ---------------------------------------------------------------------------
# Choosing an appropriate alpha
# ---------------------------------------------------------------------------
# alpha controls the strength of the L1 penalty:
#   alpha = 0      -> same as ordinary linear regression
#   larger alpha   -> coefficients shrink more (and may become exactly 0)
# alpha = 1.0 (sklearn's default) applies mild regularization on this data.
# Note: cross-validation (LassoCV) picks an alpha close to 0 for this small,
# nearly linear dataset, meaning that here regularization mostly shows its
# effect rather than improving accuracy.
alpha = 1.0

# See how the coefficient shrinks as alpha increases
for a in [0.01, 1.0, 10.0, 50.0, 100.0]:
    coef = Lasso(alpha=a).fit(X, Y).coef_
    print(f'alpha = {a:>6}: Interest_Rate coefficient = {coef[0]:.4f}')

# ---------------------------------------------------------------------------
# Model fitting with sklearn
# ---------------------------------------------------------------------------
lasso = Lasso(alpha=alpha)
lasso.fit(X, Y)

print('Intercept value: \n', lasso.intercept_)
print('Coefficient value: \n', lasso.coef_)
print('R-squared: \n', lasso.score(X, Y))

# Compare with plain linear regression to see the effect of regularization
ols = LinearRegression().fit(X, Y)
print('Linear Regression coefficient (no penalty): \n', ols.coef_)

# ---------------------------------------------------------------------------
# Scatter plot with the Lasso regression line
# ---------------------------------------------------------------------------
x_line = np.linspace(X['Interest_Rate'].min(), X['Interest_Rate'].max(), 100)
x_line_df = pd.DataFrame({'Interest_Rate': x_line})

sn.scatterplot(x='Interest_Rate', y='Stock_Index_Price', data=df, label='Actual data')
plt.plot(x_line, lasso.predict(x_line_df), color='red', label=f'Lasso (alpha={alpha})')
plt.plot(x_line, ols.predict(x_line_df), color='gray', linestyle='--', label='Linear Regression')
plt.title('Stock_Index_Price versus Interest_Rate with a Lasso regression line', y=1.05)
plt.xlabel('Interest_Rate')
plt.ylabel('Stock_Index_Price')
plt.legend()
plt.show()

# ---------------------------------------------------------------------------
# Predictions for existing data points
# ---------------------------------------------------------------------------
y_pred = lasso.predict(X)
df1 = pd.DataFrame({
    'Actual Stock Index Price': Y,
    'Predicted Stock Index Price': y_pred,
})
print(df1)

# Prediction for a new data point
New_Interest_Rate = 2.90
new_point = pd.DataFrame({'Interest_Rate': [New_Interest_Rate]})
print('Predicted Stock Index Price: \n', lasso.predict(new_point))

# ---------------------------------------------------------------------------
# Correlation matrix
# ---------------------------------------------------------------------------
numeric_col = ['Interest_Rate', 'Unemployment_Rate', 'Stock_Index_Price']
print('Correlation matrix: \n', df[numeric_col].corr())

# ---------------------------------------------------------------------------
# Model summary using statsmodels
# ---------------------------------------------------------------------------
X_const = sm.add_constant(X)

# statsmodels' regularized fit with L1_wt=1.0 is Lasso. Its objective
# (0.5 * RSS / n + alpha * |coef|) matches sklearn's, so the same alpha can be
# used. The penalty is set to 0 for the constant so the intercept is not
# shrunk, just like in sklearn.
penalty = np.array([0.0, alpha])
lasso_sm = sm.OLS(Y, X_const).fit_regularized(
    method='elastic_net', alpha=penalty, L1_wt=1.0, maxiter=10000, cnvrg_tol=1e-12
)
print('Lasso coefficients from statsmodels: \n', lasso_sm.params)

# Regularized fits don't provide a full summary table (standard errors and
# p-values are not well defined for Lasso), so we print the OLS summary of
# the features Lasso kept for statistical inference.
selected = [col for col, coef in zip(X.columns, lasso.coef_) if coef != 0]
print('Features selected by Lasso: \n', selected)
model = sm.OLS(Y, sm.add_constant(X[selected])).fit()
print(model.summary())
