def save_csv_sample_data():
        
    
    # 재현성을 위한 랜덤 시드 설정
    np.random.seed(42)
    
    # 1. 기본 데이터 개수 설정 (300개 샘플)
    num_samples = 1000
    
    # 2. ID 계층 구조 생성 (1개 Lot = 25장 Wafer 가정을 반영하여 ID 매핑)
    lot_numbers = [f"LOT_{1000 + i}" for i in range(1, (num_samples // 25) + 2)]
    batch_numbers = [f"BATCH_{500 + i}" for i in range(1, (num_samples // 5) + 2)]
    
    lot_id_list = []
    batch_id_list = []
    wafer_id_list = []
    
    for idx in range(num_samples):
        # 25장마다 Lot 변경, 5장마다 공정 Batch(Chamber 내 동시 진행 등) 변경 시뮬레이션
        lot_id_list.append(lot_numbers[idx // 25])
        batch_id_list.append(batch_numbers[idx // 5])
        wafer_id_list.append(f"WFR_{idx % 25 + 1:02d}")
    
    # 3. 공정 및 WAT(Wafer Acceptance Test) 가상 데이터 생성 (정규분포 기반)
    pecvd_thick = np.random.normal(loc=1500, scale=35, size=num_samples)  # Å (Angstrom)
    etch_rate = np.random.normal(loc=450, scale=12, size=num_samples)     # Å/min
    idsat = np.random.normal(loc=650, scale=25, size=num_samples)         # ㎂/㎛
    bvdss = np.random.normal(loc=12.5, scale=0.4, size=num_samples)       # V
    vth = np.random.normal(loc=0.7, scale=0.05, size=num_samples)         # V
    
    # 4. 결함 수(Defect) 및 수율(Yield) 생성 (공정 산포에 따른 상관관계 소폭 부여)
    # 박막이 지나치게 두껍거나 전류(Idsat)가 기준을 벗어나면 불량률이 오르는 구조 연출
    defect_base = np.random.poisson(lam=5, size=num_samples)
    anomaly_factor = (abs(pecvd_thick - 1500) / 35) + (abs(idsat - 650) / 25)
    defect_count = np.round(defect_base + (anomaly_factor * 3)).astype(int)
    
    # 수율 계산 (결함 수가 많을수록 수율 저하)
    yield_pct = 100 - (defect_count * 1.2) - np.random.uniform(0, 5, size=num_samples)
    yield_pct = np.clip(yield_pct, 0, 100)  # 0~100% 사이로 제한
    yield_pct = np.round(yield_pct, 2)
    
    # 5. 최종 Pass/Fail 판정 (수율 85% 미만은 Fail)
    pass_fail = np.where(yield_pct >= 85.0, 'Pass', 'Fail')
    
    # 6. 데이터프레임 구축
    df_semi = pd.DataFrame({
        'Lot_ID': lot_id_list,
        'Batch_ID': batch_id_list,
        'Wafer_ID': wafer_id_list,
        'PECVD_Thick': np.round(pecvd_thick, 1),
        'Etch_Rate': np.round(etch_rate, 1),
        'Idsat': np.round(idsat, 1),
        'BVdss': np.round(bvdss, 2),
        'Vth': np.round(vth, 3),
        'Defect_Count': defect_count,
        'Yield_Percentage': yield_pct,
        'Pass_Fail': pass_fail
    })
    
    # 7. 데이터 확인 및 저장
    print(f"데이터셋 형태: {df_semi.shape}")
    print("\n--- 상위 5개 데이터 미리보기 ---")
    print(df_semi.head())
    
    # 필요시 CSV 파일로 내보내기 (주석 제거 후 사용)
    df_semi.to_csv(f"data_folder/lot_sample_{num_samples}.csv", index=False)
    return   df_semi

'''
save_csv_sample_data()

'''
  
