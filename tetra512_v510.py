# Tetra-512 Sacred GBC
# Copyright (c) 2026 EL Innovations Inc. All Rights Reserved.
# PROPRIETARY AND CONFIDENTIAL. Unauthorized use, copying, distribution, or
# modification is prohibited. See the LICENSE file for terms. This software
# may be covered by one or more patents and/or pending patent applications;
# no patent rights are granted.
# SPDX-License-Identifier: LicenseRef-EL-Innovations-Proprietary

"""
Tetra-512 Sacred GBC v5.10 FINAL
================================

Fixed: Proper shuffling of data before train/test split.

Strategy selection based on:
- ratio > 2 AND separation > 0.9 → BOUNDARY
- ratio > 2 AND elongation > 2 → ELLIPSE  
- ratio > 2 → DIRECT
- otherwise → STANDARD
"""

import math
import random
import time

PHI = (1 + math.sqrt(5)) / 2
GOLDEN_ANGLE = 2 * math.pi / (PHI ** 2)

def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z)) if z >= 0 else math.exp(z) / (1.0 + math.exp(z))

def phyllotaxis(n, center, scale):
    return [[center[0] + scale * math.sqrt(i/n) * math.cos(i * GOLDEN_ANGLE),
             center[1] + scale * math.sqrt(i/n) * math.sin(i * GOLDEN_ANGLE)] for i in range(n)]

class Tetra512GBC:
    """
    Tetra-512 Sacred GBC v5.10 - Universal Classifier
    """
    
    def __init__(self, n_cells=512, beta=5.0, seed=None):
        if seed is not None:
            random.seed(seed)
        self.n_cells = n_cells
        self.beta = beta
        self.centers = []
        self.radii = []
        self.strategy = 'STANDARD'
        self.threshold = 0.5
        
        self.boundary_center = [0, 0]
        self.boundary_radius = 1.0
        self.boundary_angle = 0
        self.boundary_major = 1.0
        self.boundary_minor = 1.0
    
    def _d(self, a, b):
        return math.sqrt((a[0]-b[0])**2 + (a[1]-b[1])**2)
    
    def _center(self, pts):
        return [sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)] if pts else [0,0]
    
    def _variance(self, pts):
        if len(pts) < 2: return 0
        c = self._center(pts)
        return sum((p[0]-c[0])**2 + (p[1]-c[1])**2 for p in pts) / len(pts)
    
    def _spread(self, pts):
        if len(pts) < 2: return 1
        c = self._center(pts)
        return max(self._d(p, c) for p in pts)
    
    def _separation(self, pos, neg):
        if not pos or not neg: return 0
        neg_c = self._center(neg)
        neg_spread = self._spread(neg)
        outside = sum(1 for p in pos if self._d(p, neg_c) > neg_spread * 1.2)
        return outside / len(pos)
    
    def _ellipse_params(self, pts):
        if len(pts) < 3:
            return 0, 1.0, 1.0, 1.0
        c = self._center(pts)
        var_x = sum((p[0]-c[0])**2 for p in pts) / len(pts)
        var_y = sum((p[1]-c[1])**2 for p in pts) / len(pts)
        cov_xy = sum((p[0]-c[0])*(p[1]-c[1]) for p in pts) / len(pts)
        
        angle = 0.5 * math.atan2(2 * cov_xy, var_x - var_y) if abs(var_x - var_y) > 1e-10 else 0
        
        trace = var_x + var_y
        det = var_x * var_y - cov_xy * cov_xy
        disc = max(0, trace*trace/4 - det)
        lambda1 = trace/2 + math.sqrt(disc)
        lambda2 = trace/2 - math.sqrt(disc)
        
        major = math.sqrt(max(lambda1, 0.01)) * 2.5
        minor = math.sqrt(max(lambda2, 0.01)) * 2.5
        elongation = major / minor if minor > 0.01 else 1
        
        return angle, major, minor, elongation
    
    def _ellipse_dist(self, x):
        dx = x[0] - self.boundary_center[0]
        dy = x[1] - self.boundary_center[1]
        cos_a, sin_a = math.cos(-self.boundary_angle), math.sin(-self.boundary_angle)
        rx = dx * cos_a - dy * sin_a
        ry = dx * sin_a + dy * cos_a
        if self.boundary_major < 0.01 or self.boundary_minor < 0.01:
            return 1.0
        return math.sqrt((rx/self.boundary_major)**2 + (ry/self.boundary_minor)**2)
    
    def fit(self, X, y):
        pos = [x for x, l in zip(X, y) if l == 1]
        neg = [x for x, l in zip(X, y) if l == 0]
        
        if not pos: pos = X
        if not neg: neg = X
        
        # Compute characteristics
        pos_var = self._variance(pos)
        neg_var = self._variance(neg)
        ratio = pos_var / neg_var if neg_var > 0.001 else 1
        
        separation = self._separation(pos, neg)
        
        angle, major, minor, elongation = self._ellipse_params(neg)
        self.boundary_center = self._center(neg)
        self.boundary_angle = angle
        self.boundary_major = major
        self.boundary_minor = minor
        self.boundary_radius = self._spread(neg) * 1.3
        
        # Strategy selection
        if ratio <= 2.0:
            self.strategy = 'STANDARD'
            target = pos
        elif separation > 0.9:
            self.strategy = 'BOUNDARY'
            target = neg
        elif elongation > 2.0:
            self.strategy = 'ELLIPSE'
            target = neg
        else:
            self.strategy = 'DIRECT'
            target = pos
        
        tc = self._center(target)
        ts = self._spread(target)
        
        # Build cells
        self.centers = phyllotaxis(self.n_cells, tc, ts * 1.15)
        
        # Seed of Life pattern
        self.centers.append(list(tc))
        for i in range(12):
            self.centers.append([tc[0] + ts*0.2*math.cos(i*math.pi/6),
                                tc[1] + ts*0.2*math.sin(i*math.pi/6)])
        
        # Boundary cells
        for i in range(24):
            self.centers.append([tc[0] + ts*0.95*math.cos(i*math.pi/12),
                                tc[1] + ts*0.95*math.sin(i*math.pi/12)])
        
        # Extra cells for ELLIPSE strategy
        if self.strategy == 'ELLIPSE':
            for i in range(16):
                t = (i - 7.5) / 8 * major
                self.centers.append([tc[0] + t * math.cos(angle),
                                    tc[1] + t * math.sin(angle)])
        
        # Calibrate radii
        other = neg if self.strategy in ['STANDARD', 'DIRECT'] else pos
        self.radii = []
        for c in self.centers:
            td = sorted([self._d(p, c) for p in target])
            od = [self._d(p, c) for p in other] if other else [float('inf')]
            ci = min(len(td)-1, max(0, len(td)//8))
            r = min(td[ci] * 0.5 if td else ts*0.1, min(od) * 0.4, ts * 0.12)
            self.radii.append(max(r, 0.005))
        
        # Calibrate threshold
        self._calibrate(X, y)
        return self
    
    def _score(self, x):
        return max(sigmoid(self.beta * (r - self._d(x, c))) for c, r in zip(self.centers, self.radii))
    
    def _calibrate(self, X, y):
        best_acc, best_t = 0, 0.5
        for t in [i/20 for i in range(1, 20)]:
            preds = [self._predict_one(x, t) for x in X]
            acc = sum(p == l for p, l in zip(preds, y)) / len(y)
            if acc > best_acc:
                best_acc, best_t = acc, t
        self.threshold = best_t
    
    def _predict_one(self, x, threshold):
        score = self._score(x)
        
        if self.strategy in ['STANDARD', 'DIRECT']:
            return 1 if score >= threshold else 0
        elif self.strategy == 'BOUNDARY':
            if self._d(x, self.boundary_center) > self.boundary_radius:
                return 1
            return 1 if score < threshold else 0
        elif self.strategy == 'ELLIPSE':
            if self._ellipse_dist(x) > 1.0:
                return 1
            return 1 if score < threshold else 0
        return 0
    
    def predict(self, X):
        single = isinstance(X[0], (int, float))
        if single: X = [X]
        results = [self._predict_one(x, self.threshold) for x in X]
        return results[0] if single else results
    
    def score(self, X, y):
        preds = self.predict(X)
        return sum(p == l for p, l in zip(preds, y)) / len(y)
    
    def cell_count(self):
        return len(self.centers)

# =============================================================================
# DATA GENERATORS (with shuffle)
# =============================================================================

def shuffle_data(X, y, seed=42):
    """Shuffle data while keeping X,y paired."""
    combined = list(zip(X, y))
    random.seed(seed + 1000)  # Different seed for shuffling
    random.shuffle(combined)
    return [x for x, _ in combined], [y for _, y in combined]

def gen_fraud(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(int(n * 0.7)):
        X.append([random.gauss(0, 0.3), random.gauss(0, 0.4)])
        y.append(0)
    for _ in range(int(n * 0.3)):
        X.append([random.uniform(-2, 2), random.uniform(-2, 2)])
        y.append(1)
    return shuffle_data(X, y, seed)

def gen_medical(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(int(n * 0.6)):
        X.append([random.gauss(-0.5, 0.3), random.gauss(0.5, 0.2)])
        y.append(0)
    for _ in range(int(n * 0.4)):
        X.append([random.gauss(0.8, 0.4), random.gauss(-0.5, 0.4)])
        y.append(1)
    return shuffle_data(X, y, seed)

def gen_qc(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(int(n * 0.85)):
        X.append([random.gauss(0, 0.12), random.gauss(0, 0.12)])
        y.append(0)
    for _ in range(int(n * 0.15)):
        X.append([random.choice([-1,1])*random.uniform(0.5,1.5), 
                  random.choice([-1,1])*random.uniform(0.3,1.2)])
        y.append(1)
    return shuffle_data(X, y, seed)

def gen_network(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(int(n * 0.75)):
        X.append([random.gauss(0, 0.4), random.gauss(0, 0.3)])
        y.append(0)
    for _ in range(int(n * 0.25)):
        X.append([random.uniform(-2, 2), random.uniform(-2, 2)])
        y.append(1)
    return shuffle_data(X, y, seed)

def gen_churn(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(int(n * 0.7)):
        X.append([random.gauss(0.3, 0.3), random.gauss(-0.3, 0.3)])
        y.append(0)
    for _ in range(int(n * 0.3)):
        X.append([random.gauss(-0.8, 0.3), random.gauss(0.8, 0.4)])
        y.append(1)
    return shuffle_data(X, y, seed)

def gen_image(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(n // 2):
        X.append([random.gauss(-0.5, 0.4), random.gauss(0.5, 0.4)])
        y.append(0)
    for _ in range(n // 2):
        X.append([random.gauss(0.5, 0.4), random.gauss(-0.5, 0.4)])
        y.append(1)
    return shuffle_data(X, y, seed)

def gen_sensor(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(int(n * 0.8)):
        t = random.gauss(0, 0.4)
        X.append([t, t * 0.8 + random.gauss(0, 0.12)])
        y.append(0)
    for _ in range(int(n * 0.2)):
        X.append([random.uniform(-1.5, 1.5), random.uniform(-1.5, 1.5)])
        y.append(1)
    return shuffle_data(X, y, seed)

def gen_loan(n=500, seed=42):
    random.seed(seed)
    X, y = [], []
    for _ in range(int(n * 0.75)):
        X.append([random.gauss(-0.3, 0.3), random.gauss(0.5, 0.3)])
        y.append(0)
    for _ in range(int(n * 0.25)):
        X.append([random.gauss(0.7, 0.4), random.gauss(-0.6, 0.4)])
        y.append(1)
    return shuffle_data(X, y, seed)

# =============================================================================
# MAIN BENCHMARK
# =============================================================================

if __name__ == '__main__':
    print("=" * 80)
    print("  TETRA-512 SACRED GBC v5.10 FINAL")
    print("  φ = {:.10f} | Golden Angle = {:.6f}°".format(PHI, math.degrees(GOLDEN_ANGLE)))
    print("=" * 80)
    
    tests = [
        ("Fraud Detection", gen_fraud),
        ("Medical Diagnosis", gen_medical),
        ("Quality Control", gen_qc),
        ("Network Intrusion", gen_network),
        ("Customer Churn", gen_churn),
        ("Image Classification", gen_image),
        ("Sensor Anomaly", gen_sensor),
        ("Loan Default", gen_loan),
    ]
    
    print(f"\n{'Scenario':<22} | {'Accuracy':>8} | {'Strategy':>10} | {'Thresh':>6} | {'Train':>7}")
    print("-" * 70)
    
    total_acc = 0
    total_time = 0
    
    for name, gen in tests:
        X, y = gen(500, seed=42)
        split = int(len(X) * 0.8)
        
        m = Tetra512GBC(n_cells=512, seed=42)
        
        t0 = time.perf_counter()
        m.fit(X[:split], y[:split])
        train_ms = (time.perf_counter() - t0) * 1000
        
        acc = m.score(X[split:], y[split:])
        total_acc += acc
        total_time += train_ms
        
        print(f"{name:<22} | {acc:>7.1%} | {m.strategy:>10} | {m.threshold:>6.2f} | {train_ms:>5.0f}ms")
    
    print("-" * 70)
    print(f"{'AVERAGE':<22} | {total_acc/len(tests):>7.1%} |")
    
    # Inference speed
    print("\n  INFERENCE: ", end="")
    X, y = gen_fraud(500, seed=42)
    m = Tetra512GBC(seed=42)
    m.fit(X, y)
    
    t0 = time.perf_counter()
    for _ in range(1000): m.predict(X[0])
    ms = (time.perf_counter() - t0)
    
    print(f"{m.cell_count()} cells | {ms:.4f}ms/sample | {1000/ms:,.0f}/sec")
    print("=" * 80)
