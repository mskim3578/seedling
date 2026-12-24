# -*- coding: utf-8 -*-
"""
Created on Thu Dec 19 08:55:24 2024

@author: mskim

렛유잇의 생산이미지의 불량분석
1) 자료가 많이 없었습니다 
2) 자료증가를 하였으나   cpu overflow가 생겨서 작업을 소극적으로 하였습니다
3) 수업 
   - 이미지에서 데이터를 수집한다
   - 데이터를 기반으로 자료증가(augmentation)를 하여 새로운  이미지를 만든다
   - flask로 이미지 업로드하여 불량을 확인한다 
   - AI tensorflow를 이용한 CNN 분석
   - python 프로그램을 이용한  detail 작업 


  


"""
import tensorflow as  tf
import matplotlib.pyplot as plt
import numpy as np
from sklearn.model_selection import train_test_split
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential

from tensorflow.keras.layers import Dense, Flatten
from sklearn.metrics import confusion_matrix
import seaborn as sns
from keras.models import load_model

# from tensorflow.keras.layers import Dense, Flatten, Resizing, Rescaling
# from PIL import Image
# from tensorflow.keras.utils import plot_model

import os
import cv2

plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.family'] = "Malgun Gothic"





    

######### 1. 데이터 수집  
os.getcwd() # 작업폴더 조회

# 폴더 경로 설정
folder_path = "data3/images"  # 여기에 읽고자 하는 폴더 경로를 입력하세요.

# 폴더 내 파일 목록 가져오기
file_list = os.listdir(folder_path)




def aug_img_function(img, y) :
        # img 한개의 이미지, y 불량(0) , 우량(1)
        img_aug = tf.cast(tf.expand_dims(img, 0), tf.float64)
        auged_img = data_augmentation(img_aug)
        numpy_img = auged_img[0].numpy()
        imgs.append(numpy_img)
        imgs_y.append(y)

# augmentation 방법 정함
data_augmentation = tf.keras.Sequential([
  tf.keras.layers.RandomFlip("horizontal_and_vertical"),
  tf.keras.layers.RandomRotation(0.01),
  tf.keras.layers.RandomZoom(0.01),
])

base_shape = (400,400)
imgs = []
imgs_y = []

# 1.  데이터 수집 
for file_name in file_list:
    #print(file_name)
    img_origin = cv2.imread(folder_path+"/"+file_name)  #raw
    img_resize = cv2.resize(img_origin, base_shape)    #resize
    img_grey = cv2.cvtColor(img_resize, cv2.COLOR_BGR2GRAY)  #grey
    img=img_grey.astype(np.float64)  
    y_temp= 1 if file_name == 'origin.jpg' else 0  # 우량 1, 불량 0
    #augmentation
    augnum=4
    if y_temp==1 :
     # 우량 800개개          
        for i in range(augnum*200):            
            aug_img_function(img, y_temp)
     # 불량 이미지 179 * 5 개개      
    else :
        for i in range(augnum):
            aug_img_function(img, y_temp)



len(imgs) #816
len(imgs_y) #816


    

##################### 2. 데이터 전처리

''''
list to numpy array
numpy = np.array(list)

'''


#이미지 데이터 정규화
 
X = np.array(imgs)
y = np.array(imgs_y)
X.shape
y.shape


# train 데이터와 test 데이터 분리
x_trainS,x_testS, y_trainS,y_testS = \
  train_test_split(X,y,test_size=0.3,random_state=777)





#minmax 정규화 (x-min)/(max-min)
x_trainS = x_trainS/255 
x_testS = x_testS/255
#레이블을 onehot인코딩하기
y_trainS = to_categorical(y_trainS)
y_testS = to_categorical(y_testS)


#################### 3. 검증모델 
# 메모리 부족 현상이 계속 생김

#3_1 : 모델 구성
model1 = Sequential()
#Flatten :입력층
#         입력값을 1차원배열로 변경
#         28행28열 데이터를 28*28=784개의 1차원배열로 변경 입력
 #Flatten이여도 reshape 해야함
model1.add(Flatten(input_shape = base_shape))
model1.add(Dense(64, activation = 'relu'))
model1.add(Dense(32, activation = 'relu'))
model1.add(Dense(2, activation = 'sigmoid'))
model1.summary() 
model1.compile(optimizer='adam', \
       loss='binary_crossentropy',metrics=['acc'])
    
    
# 3_2 : 학습    
history1 = model1.fit(x_trainS,y_trainS, epochs=30,
        batch_size=50, validation_data=(x_testS,y_testS))  



history1.history["loss"][29] # 0.19616620242595673
history1.history["acc"][29]  #0.9278571605682373
history1.history["val_loss"][29] # 0.34093964099884033
history1.history["val_acc"][29] # 0.8887777924537659
#테스트데이터의 손실함수값, 정확도 출력하기
#[0.38258302211761475, 0.8741999864578247]
model1.evaluate(x_testS,y_testS)


# 3_3 : 예측하기
results = model1.predict(x_testS)
np.argmax(results[-10:],axis=-1)
np.argmax(y_testS[-10:],axis=-1)  #원본 자료


#평가하기
#혼동행렬 출력하기

cm=confusion_matrix(np.argmax(y_testS,axis=-1),\
                    np.argmax(results,axis=-1))
cm    
#혼동행렬을 heatmap으로 출력하기

plt.figure(figsize = (7, 7))
sns.heatmap(cm, annot = True, fmt = 'd',cmap = 'Blues')
plt.xlabel('예측 label', fontsize = 15)
plt.ylabel('이미지 label', fontsize = 15)
plt.xticks(np.arange(0, 2, 0.5), labels=[' ', '불량', ' ', '우량'])
plt.yticks(np.arange(0, 2, 0.5), labels=[' ', '불량', ' ', '우량'])



plt.show()
np.arange(0, 2, 0.5)




# origin 파일 저장 이미지 예측
plt.figure(figsize=(10, 10))
count=1

for file_name in file_list:
    #print(file_name)
    img_origin = cv2.imread(folder_path+"/"+file_name)  #raw
    img_resize = cv2.resize(img_origin, base_shape)    #resize
    img_grey = cv2.cvtColor(img_resize, cv2.COLOR_BGR2GRAY)  #grey
    img=img_grey.astype(np.float64)  
    img_pred=np.array([img])
    results = model1.predict(img_pred)
    result=int(np.argmax(results,axis=-1))
    
    y_temp= 1 if file_name == 'origin.jpg' else 0
    checklist=['불량', '우량']
    print(f"{checklist[y_temp]}->{checklist[result]} : {file_name}")
    if y_temp != result:     # 예측이 틀린경우 
      ax = plt.subplot(10, 3, count)
      plt.imshow(img_origin)
      plt.title(f"{checklist[y_temp]}->{checklist[result]} \n {file_name}")
      plt.axis("off")
      plt.tight_layout()
      print(count, file_name)
      count +=1  
      if count == 31 : break
    
      
plt.show()

print(count)

##############################   programe end
errlist=[]
### 전체 detection
for file_name in file_list:
    #print(file_name)
    img_origin = cv2.imread(folder_path+"/"+file_name)  #raw
    img_resize = cv2.resize(img_origin, base_shape)    #resize
    img_grey = cv2.cvtColor(img_resize, cv2.COLOR_BGR2GRAY)  #grey
    img=img_grey.astype(np.float64)  
    img_pred=np.array([img])
    results = model1.predict(img_pred)    
    result=int(np.argmax(results,axis=-1))
    
    y_temp= 1 if file_name == 'origin.jpg' else 0
    checklist=['불량', '우량']
    if y_temp != result :
        errlist.append(f"{checklist[y_temp]}->{checklist[result]} \n {file_name}")
errlist
       
    
  





##################   model 저장
####  model1.save("model/semicon.h5")
#model2 read
model1 = load_model("model/semicon.h5")
checklist=['불량', '우량']

base_shape=(400,400)
##### old image로 예측한다



