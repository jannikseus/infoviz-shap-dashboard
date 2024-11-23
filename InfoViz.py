import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report


def convert_german_decimal(df):
    """
    Convert columns with comma as decimal separator to float
    """
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                df[col] = df[col].str.replace(',', '.').astype(float)
            except:
                pass
    return df

def visualize_ml_classification(data):
    """
    Visualization of ML classification results
    
    Parameters:
    data (DataFrame): Must contain columns for classification
    """
    # Check required columns
    required_cols = ['Unfallklasse Wahr', 'Unfallklasse Vorhersage']
    if not all(col in data.columns for col in required_cols):
        print("Missing required classification columns")
        return
    
    # Confusion Matrix
    plt.figure(figsize=(10, 8))
    cm = confusion_matrix(data['Unfallklasse Wahr'], data['Unfallklasse Vorhersage'])
    class_labels = ['Leicht', 'Schwer', 'Tödlich']
    
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=class_labels,
                yticklabels=class_labels)
    plt.title('Konfusionsmatrix der Unfallklassifikation')
    plt.xlabel('Vorhergesagte Klasse')
    plt.ylabel('Tatsächliche Klasse')
    plt.tight_layout()
    plt.show()

def plot_classification_probabilities(data):
    """
    Visualize classification probabilities
    """
    # Find probability columns dynamically
    prob_columns = [col for col in data.columns if col.startswith('Wahrscheinlichkeit_')]
    
    if not prob_columns:
        print("No probability columns found")
        return
    
    plt.figure(figsize=(12, 6))
    sns.boxplot(data=data[prob_columns])
    plt.title('Verteilung der Klassifikationswahrscheinlichkeiten')
    plt.ylabel('Wahrscheinlichkeit')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def calculate_uncertainty(data):
    """
    Calculate model uncertainty metrics
    """
    prob_columns = [col for col in data.columns if col.startswith('Wahrscheinlichkeit_')]
    
    if not prob_columns:
        print("No probability columns found for uncertainty calculation")
        return
    
    # Entropy-based uncertainty
    def entropy(probs):
        return -np.sum(probs * np.log2(probs + 1e-10))
    
    data['Uncertainty_Entropy'] = data[prob_columns].apply(entropy, axis=1)
    
    plt.figure(figsize=(10, 6))
    data['Uncertainty_Entropy'].hist(bins=20)
    plt.title('Verteilung der Modell-Unsicherheit')
    plt.xlabel('Entropie-basierte Unsicherheit')
    plt.ylabel('Häufigkeit')
    plt.tight_layout()
    plt.show()
    
    
def plot_accident_types_over_time(data):
    if 'Jahr' not in data.columns or 'Unfallart' not in data.columns:
        print("Missing required columns for accident types visualization")
        return
    
    accident_types_per_year = data.groupby(['Jahr', 'Unfallart']).size().unstack(fill_value=0)

    plt.figure(figsize=(12, 7))
    accident_types_per_year.plot(kind='area', stacked=True, colormap='Blues', alpha=0.6)
    plt.title('Zeitliche Entwicklung der Unfallarten', fontsize=16)
    plt.xlabel('Jahr')
    plt.ylabel('Anzahl der Unfälle')
    plt.tight_layout()
    plt.show()



def plot_accident_heatmap(data):
    """
    Create heatmap of accidents by hour and day category
    """
    if 'Stunde' not in data.columns or 'TagKategorie' not in data.columns:
        print("Missing required columns for accident heatmap")
        return
    
    accident_heatmap = pd.crosstab(data['TagKategorie'], data['Stunde'])
    
    plt.figure(figsize=(12, 6))
    sns.heatmap(accident_heatmap, cmap='YlGnBu', annot=True, fmt="d", cbar=True)
    plt.title('Heatmap für Unfälle nach Tagkategorie und Stunde', fontsize=16)
    plt.xlabel('Stunde')
    plt.ylabel('Tag Kategorie')
    plt.tight_layout()
    plt.show()

def plot_accident_frequency_and_severity(data):
    """
    Create combined plot of accident frequency and severity
    """
    if 'Jahr' not in data.columns or 'Unfallklasse Wahr' not in data.columns:
        print("Missing required columns for accident frequency and severity plot")
        return
    
    accident_counts = data.groupby('Jahr').size()
    avg_severity = data.groupby('Jahr')['Unfallklasse Wahr'].mean()

    fig, ax1 = plt.subplots(figsize=(12, 7))

    # Histogram for accident counts
    ax1.bar(accident_counts.index, accident_counts.values, color='skyblue', alpha=0.7, label='Anzahl der Unfälle')
    ax1.set_xlabel('Jahr')
    ax1.set_ylabel('Anzahl der Unfälle', color='skyblue')
    ax1.tick_params(axis='y', labelcolor='skyblue')

    # Line plot for accident severity
    ax2 = ax1.twinx()
    ax2.plot(avg_severity.index, avg_severity.values, color='orange', label='Durchschnittliche Unfallklasse', marker='o')
    ax2.set_ylabel('Durchschnittliche Unfallklasse', color='orange')
    ax2.tick_params(axis='y', labelcolor='orange')

    plt.title('Kombination aus Unfallhäufigkeit und Unfallklasse nach Jahr', fontsize=16)
    fig.tight_layout()
    plt.show()

def plot_accident_distribution(data):
    """
    Create pie chart of accident distribution
    """
    # Use Unfalltyp instead of Unfallursache
    if 'Unfalltyp' not in data.columns:
        print("Missing Unfalltyp column for pie chart")
        return
    
    accident_types = data['Unfalltyp'].value_counts()

    plt.figure(figsize=(8, 8))
    accident_types.plot(kind='pie', autopct='%1.1f%%', startangle=90, colormap='Set3')
    plt.title('Verteilung der Unfalltypen', fontsize=16)
    plt.ylabel('')  # No y-axis label
    plt.tight_layout()
    plt.show()

def plot_shap_values(data):
    """
    Visualize SHAP values for different classes
    """
    # Find SHAP columns dynamically
    shap_columns = [col for col in data.columns if col.startswith('SHAP_')]
    
    if not shap_columns:
        print("No SHAP columns found")
        return
    
    # Boxplot of SHAP values
    plt.figure(figsize=(12, 7))
    sns.boxplot(data=data[shap_columns], palette='Set3')
    plt.title('Verteilung der SHAP-Werte', fontsize=16)
    plt.xlabel('Feature')
    plt.ylabel('SHAP-Wert')
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()
    
    # Average SHAP values by class
    shap_by_class = {}
    for cls in [0, 1, 2]:  # Explicitly use 0, 1, 2 classes
        class_columns = [col for col in shap_columns if f'SHAP_{cls}_' in col]
        if class_columns:
            # Convert to numeric first
            class_data = data[class_columns].apply(lambda x: x.str.replace(',', '.').astype(float))
            shap_by_class[f'Klasse {cls}'] = class_data.mean()
    
    # Bar plot of average SHAP values
    shap_values_combined = pd.DataFrame(shap_by_class)
    
    plt.figure(figsize=(12, 7))
    shap_values_combined.plot(kind='bar')
    plt.title('Durchschnittliche SHAP-Werte für alle Klassen', fontsize=16)
    plt.xlabel('Feature')
    plt.ylabel('Durchschnittlicher SHAP-Wert')
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()

def extend_main(data):
    """
    Extend the main function to include ML classification visualizations
    """
    #Existing visualization functions
    plot_accident_types_over_time(data)
    plot_accident_heatmap(data)
    plot_accident_frequency_and_severity(data)
    plot_accident_distribution(data)
    plot_shap_values(data)
    
    # New ML classification visualization functions
    visualize_ml_classification(data)
    plot_classification_probabilities(data)
    calculate_uncertainty(data)

# Replace the existing main() with this
def main():
    # Load data
    file_path = r"C:\Users\User\Downloads\Verkehrsunfalldaten.csv"
    data = pd.read_csv(file_path, delimiter=';')
    
    # Convert decimal separators
    data = convert_german_decimal(data)
    
    # Extended visualization including ML classification
    extend_main(data)

if __name__ == "__main__":
    main()
