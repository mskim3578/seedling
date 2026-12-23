# -*- coding: utf-8 -*-
"""
   · Pandas 라이브러리를 활용한 데이터 전처리 : 
                    레이블 인코딩, 원핫인코딩, 정규화, 결측치 처리
   · Matplotlib & Seaborn 라이브러리 활용 데이터 시각화 : 
                     Bar, Scatter, Heatmap, Histogram, Boxplot

"""


# %% 1) LabelEncoder
from sklearn.preprocessing import LabelEncoder

fruits = ["사과", "바나나", "포도", "사과"]
le = LabelEncoder()
encoded = le.fit_transform(fruits)

print(encoded)          # [1 0 2 1]  (가나다 순: 바나나=0, 사과=1, 포도=2)
print(le.classes_)      # ['바나나' '사과' '포도']
print(le.inverse_transform([0, 2]))  # ['바나나' '포도']  (원래 값으로 복원)


# %% 2) 여러 컬럼에는 OrdinalEncoder


import pandas as pd
from sklearn.preprocessing import OrdinalEncoder

df = pd.DataFrame({
    "색상": ["빨강", "파랑", "빨강", "초록"],
    "크기": ["S", "L", "M", "S"],
})

oe = OrdinalEncoder()
df[["색상", "크기"]] = oe.fit_transform(df[["색상", "크기"]])

print(df)       
print(oe.inverse_transform(df))  # ['바나나' '포도']  (원래 값으로 복원)

# 의미 있는 순서 매핑 
oe = OrdinalEncoder(categories=[["S", "M", "L"]]) 
sizes = [["S"], ["L"], ["M"]]
print(oe.fit_transform(sizes))  # [[0.] [2.] [1.]]

sizes = [["S"], ["L"], ["S"]]
print(oe.fit_transform(sizes))  # [[0.] [2.] [0.]]


# %%  one-hot encoding
import pandas as pd

df = pd.DataFrame({"과일": ["사과", "바나나", "포도", "사과"],
                   "가격": [1000, 500, 2000, 1200]})

encoded = pd.get_dummies(df, columns=["과일"], dtype=int)
print(encoded)

# %%
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.utils import to_categorical

y = ["고양이", "개", "새", "개"]

le = LabelEncoder()
y_int = le.fit_transform(y)             # label encoding [1 0 2 0]
y_onehot = to_categorical(y_int)        # 원-핫 encoding

print(le.classes_)    # ['개' '고양이' '새']  ← 컬럼 순서



# %%  ????????????????????
"""
라벨 인코딩 / 원-핫 인코딩 데모

PART 2. 모델 종류에 따른 영향 (선형 모델 vs 트리 모델)
PART 3. 학습/테스트 범주 불일치 (fit은 학습 데이터로만, 새 범주 처리)

필요 패키지: pip install numpy pandas scikit-learn
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, OrdinalEncoder

RANDOM_STATE = 42


# ---------------------------------------------------------------------------
# PART 2. 모델 종류에 따른 영향
# ---------------------------------------------------------------------------
def part2_model_type_effect():
    print("=" * 70)
    print("PART 2. 레이블 인코딩이 모델 종류에 미치는 영향")
    print("=" * 70)

    rng = np.random.default_rng(RANDOM_STATE)   

    # 순서가 없는 명목형 특성 '도시' (5개). 가나다 순으로 레이블 인코딩하면
    # 대구=0, 대전=1, 부산=2, 서울=3, 인천=4 가 된다.
    # 실제 목표값은 도시 번호와 '단조 관계가 아니다' (중간이 높고 양끝이 낮음).
    city_effect = {"대구": 10, "대전": 50, "부산": 10, "서울": 50, "인천": 10}

    n = 2000
    cities = rng.choice(list(city_effect), size=n)
    
    y = np.array([city_effect[c] for c in cities]) + rng.normal(0, 3, size=n)
    df = pd.DataFrame({"도시": cities})

    df_train, df_test, y_train, y_test = train_test_split(
        df, y, test_size=0.3, random_state=RANDOM_STATE
    )

    # (1) 레이블 인코딩: 도시 -> 정수 하나
    ordinal = OrdinalEncoder()
    X_train_label = ordinal.fit_transform(df_train)  # 학습 데이터로만 fit
    X_test_label = ordinal.transform(df_test)

    print("\n[레이블 인코딩 매핑]")
    for code, name in enumerate(ordinal.categories_[0]):
        print(f"  {name} -> {code}")

    # (2) 원-핫 인코딩: 도시 -> 5개의 0/1 컬럼
    onehot = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    X_train_oh = onehot.fit_transform(df_train)
    X_test_oh = onehot.transform(df_test)

    models = {
        "선형 회귀 (LinearRegression)": LinearRegression(),
        "랜덤 포레스트 (RandomForest)": RandomForestRegressor(
            n_estimators=100, random_state=RANDOM_STATE
        ),
    }

    rows = []
    for name, model in models.items():
        model.fit(X_train_label, y_train)
        r2_label = r2_score(y_test, model.predict(X_test_label))

        model.fit(X_train_oh, y_train)
        r2_oh = r2_score(y_test, model.predict(X_test_oh))

        rows.append({"모델": name, "레이블 인코딩 R2": r2_label, "원-핫 R2": r2_oh})

    result = pd.DataFrame(rows).set_index("모델").round(3)
    print("\n[테스트 R2 점수: 1에 가까울수록 좋음]")
    print(result.to_string())

    print(
        "\n해석:\n"
        "  - 선형 회귀는 '대구0 < 대전1 < ... < 인천4' 라는 가짜 순서를 직선으로\n"
        "    맞추려 해서 레이블 인코딩에서 성능이 크게 떨어진다. 원-핫이면 해결된다.\n"
        "  - 랜덤 포레스트는 값을 여러 번 분할하며 구간을 나눌 수 있어서\n"
        "    레이블 인코딩만으로도 잘 맞춘다."
    )


# ---------------------------------------------------------------------------
# PART 3. 학습/테스트 범주 불일치
# ---------------------------------------------------------------------------
def part3_unseen_categories():
    print("\n" + "=" * 70)
    print("PART 3. 학습 때 없던 새 범주가 테스트에 나타날 때")
    print("=" * 70)

    train = pd.DataFrame({"과일": ["사과", "바나나", "포도", "사과"]})
    test = pd.DataFrame({"과일": ["포도", "수박"]})  # '수박'은 학습 때 없던 값

    # 3-1. 기본 설정: 새 범주가 오면 오류
    print("\n[3-1] 기본 LabelEncoder: 새 범주 -> 오류")
    le = LabelEncoder()
    le.fit(train["과일"])  # 학습 데이터로만 fit
    try:
        le.transform(test["과일"])
    except ValueError as e:
        print("  ValueError 발생:", e)

    # 3-2. OrdinalEncoder: 새 범주를 -1 로 처리
    print("\n[3-2] OrdinalEncoder(handle_unknown='use_encoded_value')")
    oe = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    oe.fit(train[["과일"]])
    print("  학습 클래스:", list(oe.categories_[0]))
    print("  테스트 변환 결과 (수박은 -1):")
    print("  ", oe.transform(test[["과일"]]).ravel())

    # 3-3. OneHotEncoder: 새 범주를 전부 0 으로 처리
    print("\n[3-3] OneHotEncoder(handle_unknown='ignore')")
    ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    ohe.fit(train[["과일"]])
    print("  컬럼:", list(ohe.get_feature_names_out()))
    print("  테스트 변환 결과 (수박은 전부 0):")
    print(ohe.transform(test[["과일"]]))

    # 3-4. 잘못된 방법: 전체 데이터로 fit (데이터 누수)
    print("\n[3-4] 잘못된 방법: train+test 합쳐서 fit -> 데이터 누수")
    leaky = OrdinalEncoder()
    leaky.fit(pd.concat([train, test]))
    print("  클래스에 '수박'이 포함됨:", list(leaky.categories_[0]))
    print("  -> 오류는 사라지지만, 테스트 정보가 학습 단계에 새어 들어간 것이다.")

    # 3-5. 권장: 파이프라인으로 묶기
    print("\n[3-5] 권장: Pipeline + ColumnTransformer")
    X_train = pd.DataFrame(
        {"과일": ["사과", "바나나", "포도", "사과", "포도", "바나나"],
         "무게": [150, 120, 5, 160, 6, 110]}
    )
    y_train = [1000, 800, 3000, 1100, 3200, 700]
    X_new = pd.DataFrame({"과일": ["수박", "사과"], "무게": [5000, 155]})

    pre = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), ["과일"])],
        remainder="passthrough",
    )
    pipe = make_pipeline(pre, RandomForestRegressor(n_estimators=50, random_state=RANDOM_STATE))
    pipe.fit(X_train, y_train)  # 인코더도 학습 데이터로만 fit 됨
    print("  새 범주('수박')가 있어도 예측 가능:", pipe.predict(X_new).round(0))


part2_model_type_effect()
part3_unseen_categories()