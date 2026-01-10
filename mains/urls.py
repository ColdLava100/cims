from django.urls import path, include
from . import views

urlpatterns = [
    path('cims/', views.complainerlogin, name='complainer'),
    path('cims/login/complainer', views.complainerlogin, name='complainer'),
    path('cims/login/staff', views.stafflogin, name='staff'),
    path('cims/login/admin', views.adminlogin, name='admin'),
    path('cims/signup/', views.signup, name='signup'),
    path('cims/signup/complainer', views.complainersignup, name='complainersignup'),
    path('cims/signup/staff', views.staffsignup, name='staffsignup'),
    path('cims/staffdashboard', views.staffdashboard, name='staffdashboard'),
    path('cims/staff/manageinventoryequipment', views.manageinventoryequipment, name='manageinventoryequipment'),  
    path('cims/staff/manageinventoryequipment/addnewinventory', views.addnewinventory, name='addnewinventory'), 
    path('cims/staff/viewinventory/<str:ISN>/', views.viewinventory, name='viewinventorydetail'),
    path('cims/staff/inventory/update/<str:ISN>/', views.updateinventory, name='updateinventory'),
    path('cims/staff/inventory/delete/<str:ISN>/', views.deleteinventory, name='deleteinventory'),
    path('updateinventory/<str:ISN>/', views.updateinventory, name='updateinventory'), 
    path('cims/staff/manageinventoryequipment/addnewsupplier', views.addnewsupplier, name='addnewsupplier'),
    path("staff/viewsupplierdetail/<str:supplier_id>/", views.viewsupplierdetail, name="viewsupplierdetail"), 
    path("staff/updatesupplier/<str:supplier_id>/", views.updatesupplier, name="updatesupplier"),
    path("staff/deletesupplier/<str:supplier_id>/", views.deletesupplier, name="deletesupplier"),
    path('cims/staff/viewinventorycomplaint/', views.viewinventorycomplaint, name='viewinventorycomplaint'),
    path('cims/staff/viewcomplaintstatus/<str:complaint_id>/', views.updatecomplaintstatus, name='updatecomplaintstatus'),
    path('staff/viewcomplaintdetail/<str:complaint_id>/', views.viewcomplaintdetail, name='viewcomplaintdetail'),
    path('cims/staff/updatecomplaintreport', views.updatecomplaintreport, name='updatecomplaintreport'),
    path('cims/staff/managesupplierdetail', views.managesupplierdetail, name='managesupplierdetail'),           
    path('cims/signup/admin', views.adminsignup, name='adminsignup'),
    path('cims/complainerdashboard', views.complainerdashboard, name='complainerdashboard'),
    path('cims/complainer/newinventorycomplaint', views.newinventorycomplaint, name='newinventorycomplaint'),
    path('cims/complainer/trackcomplaintstatus', views.trackcomplaintstatus, name='trackcomplaintstatus'),
    path('cims/logout/complainer', views.complainerlogout, name='complainerlogout'),
    path('cims/logout/staff', views.stafflogout, name='stafflogout'),
    path('cims/logout/admin', views.adminlogout, name='adminlogout'),
    path('adminlogin/', views.adminlogin, name='adminlogin'),
    path('cims/admindashboard/', views.admindashboard, name='admindashboard'),
    path('cims/admin/inventoryrecordlist/', views.inventoryrecordlist, name='inventoryrecordlist'),  
    path('cims/admin/inventoryrecordreport/', views.inventoryrecordreport, name='inventoryrecordreport'),
    path('cims/admin/inventoryrecordprint/', views.inventoryrecordprint, name='inventoryrecordprint'),
    path('cims/admin/inventoryrecordlist/<str:isn>/approve/', views.inventoryapprove, name='inventoryapprove'),
    path('cims/admin/inventoryrecordlist/<str:isn>/disapprove/', views.inventorydisapprove, name='inventorydisapprove'),
    path('cims/admin/inventoryrecordlist/<str:isn>/', views.inventorydetail, name='inventorydetail'),
    path('cims/admin/inventorycomplaintlist/', views.inventorycomplaintlist, name='inventorycomplaintlist'),  
    path('cims/admin/complaint/<str:complaintID>/', views.subcomplaintdetailpage, name='a1subcomplaintdetailpage'),
    path('cims/admin/complaintrecordreport/', views.complaintrecordreport, name='complaintrecordreport'),
    path('cims/admin/complaintrecordprint/', views.complaintrecordprint, name='complaintrecordprint'),

    path('cims/admin/inventorysupplierlist/', views.inventorysupplierlist, name='inventorysupplierlist'),  
    path('cims/admin/inventorysupplierlist/', views.inventorysupplierlist, name='inventorysupplierlist'),
    path('cims/admin/subsupplierdetailpage/<str:SupplierID>/', views.subsupplierdetailpage, name='subsupplierdetailpage'),
    path('cims/admin/supplierreport/', views.supplierrecordreport, name='supplierrecordreport'),
    path('cims/admin/supplierprint/', views.supplierrecordprint, name='supplierrecordprint'),
    #path('cims/admin/manageusers/', views.manage_users, name='manage_users'),
    path('cims/staff/manageusers/', views.manage_users, name='manage_users'),
    path('cims/staff/manage_users/detail/<str:role>/<str:user_id>/', views.user_detail, name='user_detail')





]
