"""Pre-contact LDA model, monotone sigmoid calibration and frozen snapshots."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.optimize import minimize, brentq
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

WINDOWS = (500, 1000, 2000)
CATS = ['job', 'marital', 'education', 'default', 'loan_profile', 'poutcome']
NUMS = ['age', 'age_squared', 'previous_log', 'previously_contacted', 'pdays_known_log']
EPS = 1e-6


def prepare(raw):
    """Never use duration, current campaign, macro variables, or the target."""
    x = raw.copy()
    x['loan_profile'] = x.housing.astype(str)+'/'+x.loan.astype(str)
    x['age_squared'] = x.age**2
    x['previous_log'] = np.log1p(x.previous)
    x['previously_contacted'] = x.pdays.ne(999).astype(int)
    x['pdays_known_log'] = np.log1p(x.pdays.where(x.pdays.ne(999),0))
    return x[CATS+NUMS]


def pipeline():
    preprocessing = ColumnTransformer([
        ('categories',OneHotEncoder(handle_unknown='ignore',sparse_output=False),CATS),
        ('numeric',StandardScaler(),NUMS)])
    return Pipeline([('prepare',preprocessing),
        ('model',LinearDiscriminantAnalysis(solver='lsqr',shrinkage='auto'))])


def clip(p):
    return np.clip(np.asarray(p,dtype=float),EPS,1-EPS)


def prior(y):
    return float((np.sum(y)+.5)/(len(y)+1))


def fit_sigmoid(p,y):
    z,y = logit(clip(p)),np.asarray(y)
    if np.unique(y).size < 2:
        return {'a':0.,'b':float(logit(prior(y))),'converged':True,'single_class':True}
    shift = brentq(lambda b:float((expit(z+b)-y).sum()),-80,80)
    def objective(theta):
        a,b = theta
        value = a*z+b
        residual = expit(value)-y
        return float(np.mean(np.logaddexp(0,value)-y*value)),np.array([np.mean(residual*z),np.mean(residual)])
    opt = minimize(objective,[1.,shift],jac=True,method='L-BFGS-B',bounds=[(1e-6,None),(None,None)],
                   options={'maxiter':2000,'ftol':1e-12,'gtol':1e-8})
    if not opt.success:
        raise RuntimeError('Sigmoid did not converge: '+str(opt.message))
    return {'a':float(opt.x[0]),'b':float(opt.x[1]),'converged':True,
            'slope_at_lower_bound':bool(opt.x[0] < 1.01e-6)}


def calibrate(raw,recipe):
    return clip(expit(recipe['a']*logit(clip(raw))+recipe['b']))


@dataclass
class FrozenForecast:
    """Inference snapshot, NOT an autonomously updating production system."""
    name: str
    policy: dict
    estimator: object
    recipes: list
    rate: float
    weights: np.ndarray
    labels_known_until: int
    train_end: int

    def predict_proba(self,frame):
        raw = self.estimator.predict_proba(prepare(frame))[:,1]
        members = np.column_stack([np.full(len(frame),self.rate),
                                   *[calibrate(raw,r) for r in self.recipes]])
        probability = clip(members@self.weights)
        return np.column_stack([1-probability,probability])

    def ranking_score(self,frame):
        return self.estimator.predict_proba(prepare(frame))[:,1]
