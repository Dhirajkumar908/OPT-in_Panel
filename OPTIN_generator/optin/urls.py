from django.urls import path
from . import views

from django.conf import settings
from django.conf.urls.static import static


urlpatterns=[
    path('',views.index, name='index'),
    path('login', views.userlogin, name='userlogin'), 
    path('user_logout', views.user_logout, name='user_logout'),   
    path('optin',views.Add_OPTIN, name='Add_OPTIN'),   
    path('create_optin', views.optin_createPage, name="optin_createPage"),
    path('delete/<int:id>', views.delete_optin, name='delete_optin'),  
    path('headerfooter', views.headerfooter, name='headerfooter'),
    path('upload_csv', views.upload_csv, name="upload_csv"),
    path('dlt_all', views.dlt_all, name='dlt_all'),
    path('user_profile', views.user_profile, name='user_profile'),
    path('dnd_data_filter', views.dnd_data_filter, name='dnd_data_filter'),
    path('delete_dndfile/<int:id>', views.delete_dndfile, name='delete_dndfile')
    
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)