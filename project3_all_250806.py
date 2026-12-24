'''
data3 : 폴더에 모든 파일이 있고 test와 val을 별도로 작업 하지 않았음


'''



# -*- coding: utf-8 -*-
import os
import tensorflow as  tf
import matplotlib.pyplot as plt
import numpy as np
from  PIL  import Image

from tensorflow.keras.utils import to_categorical
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Flatten
from keras.models import load_model
import cv2
from set_image  import origin_to_predimage


data_augmentation=tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal_and_vertical"),
    tf.keras.layers.RandomRotation(0.01),
    tf.keras.layers.RandomZoom(0.01),    
    ]    
    )

def aug_img_function(img, y) :
    img_aug = tf.cast(tf.expand_dims(img, 0), tf.float64)
    auged_img = data_augmentation(img_aug)
    numpy_img = auged_img[0].numpy()
   
    imgs.append(numpy_img)
    imgs_y.append(y)
    
 


######### 1. 데이터 수집
def load_data(folder_path):
   global imgs, imgs_y
   file_list = os.listdir(folder_path)     # 폴더내 파일 목록 가지고 오기
   imgs=[] 
   imgs_y=[] # image numpy
   for file_name in file_list:
       #print(file_name)
       img_origin=Image.open(folder_path+"/"+file_name)
       img_grey = np.array(img_origin) 
       img=img_grey.astype(np.float64)
       # y_temp :1 우량, 0 불량
       y_temp = 1 if 'origin.jpg' in file_name else 0
       y_label=file_name.split('_')[0]
       augnum=3
       if y_temp == 1:           
           for i in range(augnum*20*50):
               aug_img_function(img, y_label)
       else:
           for i in range(augnum*50):
               aug_img_function(img, y_label)
               



def read_folder(dirname):
    global imgs_train, imgs_y
    folderlist = os.listdir(dirname)
    for f_folder in folderlist:
        if os.path.isdir(dirname+"/"+f_folder):
            read_folder(dirname+"/"+f_folder)
        else:
            fname=dirname
            print(dirname+"/"+f_folder)
       
read_folder("origin")     



# 2.데이터 전처리
def preprocess():
    global x_trainS,x_testS, y_trainS,y_testS, x_val,y_val
    p_x=np.array(imgs)
    p_y=np.array(imgs_y)    
    # train 데이터와 test 데이터 분리
    x_trainS1,x_testS, y_trainS1,y_testS = \
      train_test_split(p_x,p_y,test_size=0.3
                       ,random_state=777)
      
    x_trainS,x_val, y_trainS,y_val = \
       train_test_split(x_trainS1,y_trainS1,test_size=0.3
                        ,random_state=777)
       
    #minmax 정규화 (x-min)/(max-min)
    x_trainS = x_trainS/255 
    x_testS = x_testS/255  
    x_val = x_val/255  
    #레이블을 onehot인코딩하기
    y_trainS = to_categorical(y_trainS)
    y_testS = to_categorical(y_testS)
    y_val = to_categorical(y_val)






# 3-1.model 정의
def set_model(base_shape):    
    global model, history
    #model = tf.keras.models.Sequential()  # import 정의 않함
    model = Sequential()   # model clear setting
    model.add(Flatten(input_shape = base_shape))
    model.add(Dense(64, activation='relu'))
    model.add(Dense(32, activation='relu'))
    model.add(Dense(11, activation='softmax'))  #multi classfication
    #  softmax multi classfication
    model.compile(optimizer='adam', 
                  loss='categorical_crossentropy',metrics=['acc'])
    # 3_2 : 학습    
    history = model.fit(x_trainS,y_trainS, epochs=30,
            batch_size=50, validation_data=(x_val,y_val))      
    



def get_evaluation():
    model.evaluate(x_testS,y_testS)
    #평가하기
    #혼동행렬 출력하기
    results = model.predict(x_testS)
    from sklearn.metrics import confusion_matrix
    cm=confusion_matrix(np.argmax(y_testS,axis=-1),\
                        np.argmax(results,axis=-1))
    cm    
    #혼동행렬을 heatmap으로 출력하기
    import seaborn as sns
    plt.figure(figsize = (7, 7))
    sns.heatmap(cm, annot = True, fmt = 'd',cmap = 'Blues')
    plt.xlabel('예측 label', fontsize = 15)
    plt.ylabel('이미지 label', fontsize = 15)
    # plt.xticks(np.arange(0, 2, 0.5), labels=[' ', '불량', ' ', '우량'])
    # plt.yticks(np.arange(0, 2, 0.5), labels=[' ', '불량', ' ', '우량'])
    plt.show()

def get_prediction(folder_path):
 
    file_list = os.listdir(folder_path)
    count=0    
    for file_name in file_list:
        img_origin=Image.open(folder_path+"/"+file_name)
        x,y=origin_to_predimage(folder_path+"/"+file_name)
        x=x.reshape(1, 50,50)
        results = model.predict(x)
        result=np.argmax(results,axis=-1)
        if result == y : count +=1
    
    print(count/len(file_list)*100,"%")

    
get_prediction('data3')    




#################  function end


load_data('data3_test50')    # 50 size 이미지로  imgs data set 만들기



preprocess()
base_shape=(50,50)
set_model(base_shape)
get_evaluation()

model.save("semiconfinal.keras")



#####  1. test자료 예측

x_testS = np.array(imgs)/255 
y_testS = to_categorical(np.array(imgs_y))

results = model.predict(x_testS)
preds=np.argmax(results,axis=-1)
y_labels=np.argmax(y_testS,axis=-1)

count=0
for y,p in zip(y_labels,preds) :
    if y==p: count+=1

print(count/len(y_labels)*100,"%")



########## 2. origin data 예측
get_prediction("train")






imgs = np.load('imgs50_50.npy')
imgs_y=np.load('imgs50_50_y.npy')


######## origin 자료 예측










####################     test 
model=load_model('model/semicon.h5')



# 3_4 : 예측하기
results = model.predict(x_testS)
np.argmax(results[-10:],axis=-1)
np.argmax(y_testS[-10:],axis=-1)  #원본 자료

'''
np.argmax(results[-10:],axis=-1)
Out[52]: array([0, 0, 0, 0, 0, 0, 0, 0, 0, 1], dtype=int64)

np.argmax(y_testS[-10:],axis=-1)  #원본 자료
Out[53]: array([0, 0, 0, 0, 0, 0, 0, 0, 0, 1], dtype=int64)


array([[0.80398583, 0.15973993],
       [0.96269846, 0.02488795],
       [0.9963227 , 0.00241031],
       [0.9265983 , 0.05246492],
       [0.65602386, 0.27895993],
       [0.99224645, 0.00506359],
       [0.9655453 , 0.02336174],
       [0.96077573, 0.02595303],
       [0.9092026 , 0.06646245],
       [0.19202787, 0.8065987 ]],
'''











#  


#   예측



# 저장 이미지 예측



########  save file        
len(imgs)   #1895
len(imgs_y)   #1895

np.save('imgs50_50.npy', imgs)
np.save('imgs50_50_y.npy', imgs_y)
model.save('model/semicon.keras')

loaded_arr = np.load('my_array.npy')