# -*- coding: utf-8 -*-
"""
   · Pandas 라이브러리를 활용한 데이터 전처리 : 
                    레이블 인코딩, 원핫인코딩, 정규화, 결측치 처리
   · Matplotlib & Seaborn 라이브러리 활용 데이터 시각화 : 
                     Bar, Scatter, Heatmap, Histogram, Boxplot
pip install matplotlib seaborn
pip install scikit-learn

"""


# %% 1) LabelEncoder

from sklearn.preprocessing import LabelEncoder

fruits = ["사과", "바나나", "포도", "사과", "고구마"]
sortli = sorted(fruits)

le = LabelEncoder()


encoded = le.fit_transform(fruits)

print(encoded)          # [2 1 3 2 0]
print(le.classes_)      # ['고구마' '바나나' '사과' '포도'] 
print(le.inverse_transform([0, 2])) # ['고구마' '사과']






# %% 2) 여러 컬럼에는 OrdinalEncoder
import pandas as pd
from sklearn.preprocessing import OrdinalEncoder

df = pd.DataFrame({
    "색상": ["빨강", "파랑", "빨강", "초록"],  #한글 순서
    "크기": ["S", "L", "M", "S"],
})

sortcol = sorted(df['색상'])
sortsize = sorted(df['크기']) #알파벳 순서

df_encoder=df.copy()
oe = OrdinalEncoder()
df_encoder[["색상", "크기"]] = oe.fit_transform(df_encoder[["색상", "크기"]])

print(df_encoder["색상"])       
print(oe.inverse_transform(df_encoder))  # ['바나나' '포도']  (원래 값으로 복원)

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
y_int = le.fit_transform(y)   
# label encoding [1 0 2 0]
y_onehot = to_categorical(y_int)    

# 원-핫 encoding
# np.arrayay([[0., 1., 0.],
#        [1., 0., 0.],
#        [0., 0., 1.],
#        [1., 0., 0.]])

print(le.classes_)    # ['개' '고양이' '새']  ← 컬럼 순서




# 정규화 
import numpy as np
from sklearn.preprocessing import (
    MaxAbsScaler,
    MinMaxScaler,
    Normalizer,
    RobustScaler,
    StandardScaler,
)

X_train = np.array([
    [50.0, 2.0],
    [80.0, 5.0],
    [90.0, 8.0],
    [100.0, 10.0],
    [200.0, 1.0],  # 이상치(outlier) 포함 예시
])

scalers = {
    "MinMaxScaler (0~1)": MinMaxScaler(),
    "StandardScaler (mean=0, std=1)": StandardScaler(),
    "RobustScaler (median/IQR)": RobustScaler(),
    "MaxAbsScaler (max abs=1)": MaxAbsScaler(),
  
}

for name, scaler in scalers.items():
    transformed = scaler.fit_transform(X_train)
    print(f"[{name}]\n{np.round(transformed, 3)}\n")


'''
[MinMaxScaler (0~1)]
[[0.    0.111]
 [0.2   0.444]
 [0.267 0.778]
 [0.333 1.   ]
 [1.    0.   ]]

[StandardScaler (mean=0, std=1)]
[[-1.062 -0.933]
 [-0.472 -0.058]
 [-0.275  0.816]
 [-0.079  1.4  ]
 [ 1.889 -1.225]]

[RobustScaler (median/IQR)]
[[-2.    -0.5  ]
 [-0.5    0.   ]
 [ 0.     0.5  ]
 [ 0.5    0.833]
 [ 5.5   -0.667]]

[MaxAbsScaler (max abs=1)]
[[0.25 0.2 ]
 [0.4  0.5 ]
 [0.45 0.8 ]
 [0.5  1.  ]
 [1.   0.1 ]]




MinMaxScaler: 값의 경계를 [0, 1] 등으로 맞출 때(단, 극단값에 민감)
StandardScaler: 선형모델·SVM·PCA 등 평균 0·분산 1 가정이 유리할 때   
RobustScaler: 이상치가 많아 중앙값/IQR 기준이 필요할 때   
MaxAbsScaler: 절대값의 최댓값(max(|X|))으로 나누어 대략 [-1, 1]     
'''


# %% 결측값 처리
'''
1. 결측값 처리 : 값이 없는 경우.
        - isnull() : 결측값인 경우 True, 일반값인 경우 False
        - notnull() : 결측값인 경우 False, 일반값인 경우 True
        - dropna() : 결측값 제거 함수
              dropna(axis=1,thresh=500) : 결측값이 500개 이상인 컬럼 제거
              dropna(subset=[컬럼명],how=any/all, axis=0) :결측값을 가지고 있는 행 제거
                                              any:한개라도 결측값.
                                              all:모두 결측값
        - fillna() :결측값 치환
           fillna(치환값,inplace=True)
           fillna(방법,inplace=True) : method="ffill"/"bfill" :앞의값/뒤의값
           
    2. 중복데이터 처리 
       - duplicated() : 중복데이터 찾기. 첫번째 데이터는 False, 
                        같은 데이터인 경우 두번째 True       
       - drop_duplicates() : 중복데이터를 제거. 중복된 데이터 중 한개는 남김.
    3. 오류데이터 존재.
       - 결측값 치환 : 결측값(np.nan) 
                 replace(오류문자열, np.nan, inplace=True)


'''

####   01 결측치 처리
# %%
data = {
    "A": [1, 2, np.nan, 4, 4],
    "B": [5, np.nan, np.nan, 8, 8],
    "C": ["정상", "오류문자", "정상", "정상", "정상"],
}
'''
     A    B     C
0  1.0  5.0    정상
1  2.0  NaN  오류문자
2  NaN  NaN    정상
3  4.0  8.0    정상
4  4.0  8.0    정상
'''
df = pd.DataFrame(data)
# 1. df.isnull() 결측값 처리 
print(df.isnull())
# - notnull() : 결측값인 경우 False, 일반값인 경우 True
print("\n[notnull() 결과]")
print(df.notnull())

# %%
# - dropna() : 결측값 제거 함수
# dropna(axis=1, thresh=2) : 정상값이 thresh=4개 미만인 컬럼 제거
# !!!!!!  inplace=True 없음 
print(df.dropna(axis=1, thresh=4))  #B 지워졌음

# dropna(subset=['컬럼명'], how='any', axis=0) : 특정 컬럼에 결측값이 한 개라도 있는 행 제거
print(df.dropna(subset=["A"], how="any", axis=0))

# - fillna() : 결측값 치환
# fillna(치환값, inplace=True) -> 여기서는 복사본으로 확인
print(df.fillna(0))

# fillna(method='ffill' 또는 'bfill') : 
# 앞의 값(ffill) 또는 뒤의 값(bfill)으로 치환 deprecate
# ※ 최신 pandas 버전에서는 method 대신 ffill() 또는 bfill() 함수 사용을 권장합니다.
print(df.ffill())


# %%
# 2. 중복데이터 처리
# - duplicated() : 중복데이터 찾기. 첫번째 데이터는 False, 같은 데이터인 경우 두번째 True
print(df.duplicated())

# - drop_duplicates() : 중복데이터를 제거. 중복된 데이터 중 한개는 남김.
print(df.drop_duplicates())

# 3. 오류데이터 존재
# - 결측값 치환 : 결측값(np.nan)으로 만들고 처리하기
# replace(오류문자열, np.nan, inplace=True)
df_replaced = df.copy() 
df_replaced.replace("오류문자", np.nan, inplace=True)
print(df_replaced)





# %%  ????????????????????
########   test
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
