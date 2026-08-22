"""
Recommendation System using Content-Based Filtering + User History.
- Builds a feature matrix of all holiday packages
- Computes cosine similarity between packages
- Uses user booking history to recommend similar packages
"""

import numpy as np
import joblib
import os
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'saved_models', 'recommender_matrix.pkl')


def _build_feature_matrix(packages):
    """Convert packages queryset into a numeric feature matrix."""
    features = []
    ids = []
    for pkg in packages:
        features.append([
            pkg.duration_days,
            float(pkg.price_per_person),
            float(pkg.avg_rating),
            int(pkg.includes_flight),
            int(pkg.includes_hotel),
            int(pkg.includes_meals),
            int(pkg.includes_transfers),
            pkg.category_id or 0,
        ])
        ids.append(pkg.id)

    if not features:
        return None, []

    scaler = MinMaxScaler()
    matrix = scaler.fit_transform(np.array(features))
    return matrix, ids


def get_similar_packages(package_id, top_n=6):
    """Get top N similar packages based on content similarity."""
    from holidays.models import HolidayPackage

    packages = list(HolidayPackage.objects.filter(is_active=True).select_related('category'))
    if len(packages) < 2:
        return []

    matrix, ids = _build_feature_matrix(packages)
    if matrix is None or package_id not in ids:
        return []

    idx = ids.index(package_id)
    sim_scores = cosine_similarity([matrix[idx]], matrix)[0]

    # Sort by similarity, exclude self
    scored = sorted(
        [(ids[i], sim_scores[i]) for i in range(len(ids)) if ids[i] != package_id],
        key=lambda x: x[1],
        reverse=True
    )

    similar_ids = [pkg_id for pkg_id, _ in scored[:top_n]]
    # Preserve order
    pkg_map = {p.id: p for p in packages}
    return [pkg_map[pid] for pid in similar_ids if pid in pkg_map]


def get_recommendations_for_user(user_id, top_n=6):
    """
    Recommend packages based on user's booking history.
    Finds packages similar to what user has booked before.
    """
    from holidays.models import HolidayPackage
    from bookings.models import HolidayBooking, Booking

    # Get user's previously booked package IDs
    booked_ids = list(
        HolidayBooking.objects.filter(
            booking__user_id=user_id,
            booking__status__in=['CONFIRMED', 'COMPLETED']
        ).values_list('package_id', flat=True)
    )

    packages = list(HolidayPackage.objects.filter(is_active=True).select_related('category'))
    if len(packages) < 2:
        return []

    matrix, ids = _build_feature_matrix(packages)
    if matrix is None:
        return []

    if not booked_ids:
        # Cold start: return top rated packages
        return sorted(packages, key=lambda p: float(p.avg_rating), reverse=True)[:top_n]

    # Average the feature vectors of booked packages as user preference vector
    booked_indices = [ids.index(bid) for bid in booked_ids if bid in ids]
    if not booked_indices:
        return sorted(packages, key=lambda p: float(p.avg_rating), reverse=True)[:top_n]

    user_vector = matrix[booked_indices].mean(axis=0).reshape(1, -1)
    sim_scores = cosine_similarity(user_vector, matrix)[0]

    scored = sorted(
        [(ids[i], sim_scores[i]) for i in range(len(ids)) if ids[i] not in booked_ids],
        key=lambda x: x[1],
        reverse=True
    )

    rec_ids = [pkg_id for pkg_id, _ in scored[:top_n]]
    pkg_map = {p.id: p for p in packages}
    return [pkg_map[pid] for pid in rec_ids if pid in pkg_map]
