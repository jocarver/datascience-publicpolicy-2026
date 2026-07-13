import pandas as pd
import statsmodels.api as sm

class RegressionInterpreter:

    def __init__(self, filepath, target, feature, form_type='level-level'):
        self.filepath = filepath
        self.target = target
        self.feature = feature
        self.form_type = form_type
    
    def _load_data(self, filepath):
        data = pd.read_csv(filepath).dropna()
        return data
    
    def _fit_ols(self, data, target, feature, form_type):
        # prepare independent and dependent variables depending on the form-type
        if form_type.lower() == 'log-log':
            X = np.log(data[feature])
            X = sm.add_constant(X)
            y = np.log(data[target])
        elif form_type.lower() == 'level-log':
            X = np.log(data[feature])
            X = sm.add_constant(X)
            y = data[target]
        elif form_type.lower() == 'log-level' or form_type.lower() == 'percent-change':
            X = sm.add_constant(data[feature])
            y = np.log(data[target])
        else:
            X = sm.add_constant(data[feature])
            y = data[target]
        
        fit = sm.OLS(y,X).fit()
        return fit
            
    def _interpret(self, fit):
        b0 = fit.params.iloc[0]
        b1 = fit.params.iloc[1]
        r_squared = fit.rsquared
        b0_pval = fit.pvalues.iloc[0]
        b1_pval = fit.pvalues.iloc[1]
        model_pval = fit.f_pvalue

        xvar = self.feature
        yvar = self.target

        first_string = f"Ran regression of {yvar} vs. {xvar} as {self.form_type.lower()}"
                        
        last_string = f'R-squared is {r_squared:.3f} and p-values are b0: {b0_pval:.5f}, b1: {b1_pval:.5f}, model: {model_pval:.5f}'

        if self.form_type.lower() == 'log-log':
            middle_string = f'a 1% change in {xvar} is associated with a {b1:.1f}% change in {yvar}'
        elif self.form_type.lower() == 'level-log':
            middle_string = f'a 1% change in {xvar} is associated with a {b1} unit change in {yvar}',
        elif self.form_type.lower() == 'log-level':
            middle_string = f'a unit change in {xvar} is associated with a {b1:.1f}% change in {yvar}',
        elif self.form_type.lower() == 'percent-change':
            percent_change = (np.exp(b1)-1)*100
            middle_string = f'a unit change in {xvar} is associated with exactly a {percent_change:.1f}% change in {yvar}',
        else:
            middle_string = f'a unit change in {xvar} is associated with a {b1:.4f} unit change in {yvar}'
        print(f"""
        {first_string}
        {middle_string}
        {last_string}
        """)

    def run(self):
        data = self._load_data(self.filepath)
        fit = self._fit_ols(data, self.target, self.feature, self.form_type)
        self._interpret(fit)

