"""
Chakra Analysis Module
Maps HRV frequency bands to chakra energy centers
"""

import pandas as pd
import numpy as np
from typing import Dict, List


class ChakraAnalyzer:
    """Analyze chakra balance based on HRV frequency bands"""
    
    def __init__(self):
        """Initialize chakra analyzer with frequency mappings"""
        self.chakra_mapping = {
            'Root': {
                'frequency_band': 'VLF',
                'description': 'Grounding, survival, security',
                'color': 'Red',
                'location': 'Base of spine'
            },
            'Sacral': {
                'frequency_band': 'LF_low',
                'description': 'Creativity, emotions, sexuality',
                'color': 'Orange',
                'location': 'Lower abdomen'
            },
            'Solar Plexus': {
                'frequency_band': 'LF_high',
                'description': 'Personal power, confidence, control',
                'color': 'Yellow',
                'location': 'Upper abdomen'
            },
            'Heart': {
                'frequency_band': 'HF_low',
                'description': 'Love, compassion, connection',
                'color': 'Green',
                'location': 'Center of chest'
            },
            'Throat': {
                'frequency_band': 'HF_mid',
                'description': 'Communication, expression, truth',
                'color': 'Blue',
                'location': 'Throat'
            },
            'Third Eye': {
                'frequency_band': 'HF_high',
                'description': 'Intuition, wisdom, insight',
                'color': 'Indigo',
                'location': 'Forehead (between eyes)'
            },
            'Crown': {
                'frequency_band': 'Total_balance',
                'description': 'Spiritual connection, consciousness',
                'color': 'Violet',
                'location': 'Top of head'
            }
        }
    
    def calculate_chakra_scores(self, df_hrv: pd.DataFrame) -> Dict:
        """
        Calculate chakra balance scores from HRV frequency data
        
        Args:
            df_hrv: DataFrame with HRV frequency features
            
        Returns:
            Dictionary mapping chakras to balance scores (0-100)
        """
        # Calculate mean values for each frequency band
        vlf_mean = df_hrv['vlf'].mean()
        lf_mean = df_hrv['lf'].mean()
        hf_mean = df_hrv['hf'].mean()
        total_power_mean = df_hrv['total_power'].mean()
        lf_hf_ratio_mean = df_hrv['lf_hf_ratio'].mean()
        
        # Handle NaN values
        vlf_mean = vlf_mean if not pd.isna(vlf_mean) else 0
        lf_mean = lf_mean if not pd.isna(lf_mean) else 0
        hf_mean = hf_mean if not pd.isna(hf_mean) else 0
        total_power_mean = total_power_mean if not pd.isna(total_power_mean) else 1
        
        # Normalize to 0-100 scale
        total = vlf_mean + lf_mean + hf_mean
        if total == 0:
            total = 1
        
        # Map frequency bands to chakras
        chakra_scores = {
            'Root': self._normalize_score(vlf_mean, total) * 100,
            'Sacral': self._normalize_score(lf_mean * 0.4, total) * 100,
            'Solar Plexus': self._normalize_score(lf_mean * 0.6, total) * 100,
            'Heart': self._normalize_score(hf_mean * 0.4, total) * 100,
            'Throat': self._normalize_score(hf_mean * 0.3, total) * 100,
            'Third Eye': self._normalize_score(hf_mean * 0.3, total) * 100,
            'Crown': self._calculate_overall_balance(
                vlf_mean, lf_mean, hf_mean, lf_hf_ratio_mean
            )
        }
        
        return chakra_scores
    
    def _normalize_score(self, value: float, total: float) -> float:
        """Normalize a value relative to total"""
        if total == 0:
            return 0.0
        return min(value / total, 1.0)
    
    def _calculate_overall_balance(
        self, 
        vlf: float, 
        lf: float, 
        hf: float, 
        lf_hf_ratio: float
    ) -> float:
        """
        Calculate overall chakra balance (Crown chakra)
        Based on harmony between frequency bands
        """
        if pd.isna(lf_hf_ratio) or lf_hf_ratio == 0:
            balance_ratio = 0.5
        else:
            # Ideal LF/HF ratio is around 1-2
            ideal_ratio = 1.5
            ratio_diff = abs(lf_hf_ratio - ideal_ratio)
            balance_ratio = max(0, 1 - (ratio_diff / 10))
        
        # Consider power distribution
        total = vlf + lf + hf
        if total > 0:
            # Calculate coefficient of variation
            powers = [vlf, lf, hf]
            mean_power = np.mean(powers)
            std_power = np.std(powers)
            cv = std_power / mean_power if mean_power > 0 else 1
            
            # Lower CV indicates better balance
            distribution_score = max(0, 1 - cv)
        else:
            distribution_score = 0.5
        
        # Combine scores
        overall_balance = (balance_ratio * 0.6 + distribution_score * 0.4) * 100
        
        return overall_balance
    
    def identify_imbalances(self, chakra_scores: Dict) -> List[Dict]:
        """
        Identify chakras that are significantly imbalanced
        
        Args:
            chakra_scores: Dictionary of chakra balance scores
            
        Returns:
            List of imbalanced chakras with recommendations
        """
        mean_score = np.mean(list(chakra_scores.values()))
        std_score = np.std(list(chakra_scores.values()))
        
        imbalances = []
        
        for chakra, score in chakra_scores.items():
            if chakra == 'Crown':
                continue  # Crown is overall balance, not individual
            
            # Check if significantly below average
            if score < (mean_score - std_score):
                imbalances.append({
                    'chakra': chakra,
                    'score': round(score, 2),
                    'status': 'underactive',
                    'severity': 'high' if score < (mean_score - 2 * std_score) else 'moderate'
                })
            elif score > (mean_score + std_score):
                imbalances.append({
                    'chakra': chakra,
                    'score': round(score, 2),
                    'status': 'overactive',
                    'severity': 'high' if score > (mean_score + 2 * std_score) else 'moderate'
                })
        
        return imbalances
    
    def generate_balancing_plan(self, chakra_scores: Dict) -> Dict:
        """
        Generate personalized chakra balancing recommendations
        
        Args:
            chakra_scores: Dictionary of chakra balance scores
            
        Returns:
            Dictionary containing balancing plan
        """
        imbalances = self.identify_imbalances(chakra_scores)
        
        recommendations = {
            'Root': {
                'underactive': [
                    'Practice grounding exercises (walking barefoot on earth)',
                    'Physical exercise and yoga poses (Mountain pose, Warrior)',
                    'Focus on basic needs: sleep, nutrition, safety',
                    'Red color therapy, root vegetables'
                ],
                'overactive': [
                    'Practice mindfulness and meditation',
                    'Reduce stress and anxiety triggers',
                    'Balance with upper chakra work (meditation, spirituality)'
                ]
            },
            'Sacral': {
                'underactive': [
                    'Creative expression (art, music, dance)',
                    'Hip-opening yoga poses',
                    'Emotional release work',
                    'Orange foods and color therapy'
                ],
                'overactive': [
                    'Set healthy emotional boundaries',
                    'Practice moderation and balance',
                    'Grounding exercises'
                ]
            },
            'Solar Plexus': {
                'underactive': [
                    'Core strengthening exercises',
                    'Build confidence through small achievements',
                    'Practice assertiveness',
                    'Yellow color therapy, sunlight exposure'
                ],
                'overactive': [
                    'Practice letting go of control',
                    'Relaxation and stress management',
                    'Heart-centered meditation'
                ]
            },
            'Heart': {
                'underactive': [
                    'Practice compassion and forgiveness',
                    'Heart-opening yoga poses (Camel, Cobra)',
                    'Breath work (pranayama)',
                    'Spend time in nature, green environments'
                ],
                'overactive': [
                    'Set healthy boundaries in relationships',
                    'Self-care and self-love practices',
                    'Balance giving and receiving'
                ]
            },
            'Throat': {
                'underactive': [
                    'Practice speaking your truth',
                    'Singing, chanting, mantra meditation',
                    'Neck stretches and shoulder openers',
                    'Blue color therapy'
                ],
                'overactive': [
                    'Practice listening more than speaking',
                    'Mindful communication',
                    'Silence and quiet meditation'
                ]
            },
            'Third Eye': {
                'underactive': [
                    'Meditation and visualization practices',
                    'Intuition development exercises',
                    'Limit screen time, practice focus',
                    'Indigo color therapy'
                ],
                'overactive': [
                    'Ground yourself with physical activity',
                    'Reduce overthinking and analysis',
                    'Connect with the physical world'
                ]
            }
        }
        
        plan = {
            'overall_balance_score': round(chakra_scores.get('Crown', 0), 2),
            'chakra_scores': {k: round(v, 2) for k, v in chakra_scores.items()},
            'imbalances': imbalances,
            'recommendations': []
        }
        
        # Generate specific recommendations for imbalanced chakras
        for imbalance in imbalances:
            chakra = imbalance['chakra']
            status = imbalance['status']
            
            if chakra in recommendations and status in recommendations[chakra]:
                plan['recommendations'].append({
                    'chakra': chakra,
                    'status': status,
                    'severity': imbalance['severity'],
                    'actions': recommendations[chakra][status]
                })
        
        return plan
    
    def analyze(self, df_hrv: pd.DataFrame) -> Dict:
        """
        Complete chakra analysis pipeline
        
        Args:
            df_hrv: HRV DataFrame with frequency features
            
        Returns:
            Dictionary containing chakra analysis and balancing plan
        """
        chakra_scores = self.calculate_chakra_scores(df_hrv)
        balancing_plan = self.generate_balancing_plan(chakra_scores)
        
        return {
            'chakra_mapping': self.chakra_mapping,
            'analysis': balancing_plan
        }
