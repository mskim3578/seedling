import cv2
import numpy as np
import os


'''
전체 오리진 이미지를 가지고 np data set을 만들고 처리 하였음 100% 나왔음


불규칙한 이미지 사이즈를 고정 하고 이미지의 edge작업을 하여 새로운 이미지로 저장한다

pip install opencv-python


1. square_image : 이미지의 size를 고정한다 : max width나 height를 가진 정사작형의 이미지로 만든다
2. edge_image :  이미지의 edge를 뜬다 : 
3. resize_image : resize를 한다 :   
   
'''
######    
def square_image(greyimg, max_dim):
    width=greyimg.shape[0]
    height=greyimg.shape[1]
    # 더 긴 변의 길이를 기준으로 정사각형 크기 결정
    squared_img = np.zeros(max_dim, dtype=greyimg.dtype)
    # 이미지 중앙에 원본 이미지 복사
    bottom = (max_dim[0]-width)
    right = (max_dim[1]-height) 
    # 추가 내용은 width는 ---> left
    #  height 는 ----> bottom 으로 한다
    
    squared_img = cv2.copyMakeBorder(greyimg, 0, bottom, 0, right, 
                     cv2.BORDER_CONSTANT, value=(0, 0, 0)) # 검정색 테두리 추가
   
    return squared_img


        
def edge_image(grayimg) :
    low_threshold = 20
    high_threshold = 140
    edge = cv2.Canny(grayimg, low_threshold, high_threshold)
    return edge

def resize_image(grayimg, resize_dim):
    grayimg=cv2.resize(grayimg, resize_dim, 
                       fx=0, fy=0, interpolation=cv2.INTER_AREA)
    return grayimg

  

def origin_to_predimage(filename, max_dim=(599,599),
                        resize_dim=(50,50)):
    print(filename)
    img = cv2.imread(filename)   # filename origin file
    grayimg = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    squareimg=square_image(grayimg, max_dim)
    edgeimg=edge_image(squareimg)
    grayimg=resize_image(edgeimg, resize_dim)
    label=filename.split("_")[1]
    
    # predict시에 argmax 이므로 int임
    return grayimg, int(label)

    

# origin  to  img50 파일로 저장 
def newimage_save(fpath="data3",max_dim=(599,599), resize_dim=(50,50)):
    filepath = os.listdir(fpath)    # data3
    folder_path=f'data3_{resize_dim[0]}'   # data3_50
    print(folder_path)
    for filename in filepath:    
        img = cv2.imread(fpath+"/"+filename)
        grayimg = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) # gray img 변환
        squareimg=square_image(grayimg, max_dim)  # 원본이미지의 max 정사각형 
        edgeimg=edge_image(squareimg)  # 엣지 이미지 
        resizeimg=resize_image(edgeimg, resize_dim)  # 작은 사이즈로 축소 
        # y label 정하여 이미지 이름에 추가 
        label=filename.split("_")[1]   #0b31a750-type_7_1.jpg 
        os.makedirs(folder_path, exist_ok=True)
        cv2.imwrite(f'{folder_path}/{label}_{filename}', resizeimg)


    



#newimage_save()  #새로운 이미지 저장시에 실행
