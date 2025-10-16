from django.contrib import admin
from .models import *
# Register your models here.
@admin.register(OptIN)
class AdminOptin(admin.ModelAdmin):
    list_display=['user','name', 'number', 'email', 'data']

@admin.register(HeaderFooter)
class AdminHeaderFooter(admin.ModelAdmin):
    list_display=['user','name', 'header', 'footer']

@admin.register(User_account)
class AdminUser_account(admin.ModelAdmin):
    list_display=['user', 'credit']


#DND, non dnd file model register
@admin.register(DNDFile)
class adminDNDfile(admin.ModelAdmin):
    list_display=['user', 'dnd_file','non_dnd_file', 'created_at', 'uploaded_file']

#dnd filter credit model register
@admin.register(DND_credit)
class admin_DND_credit(admin.ModelAdmin):
    list_display=['user_name', 'credit', 'added_at']


#// change the site name

admin.site.site_header = "ConsentFlow"

# #//change the site title

admin.site.site_title = "ConsentFlow"

#admin site intex title
admin.site.index_title = 'ConsentFlow Admin Dashbord'   