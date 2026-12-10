from . import CONFIG, ParkrunAnalysis


analysis = ParkrunAnalysis(CONFIG.storage)

df = analysis.get_dataframe()

print(df.head())