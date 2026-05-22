#AUTHOR: Jack Connolly
from django.contrib import admin
from .models import Project,Skill,Engineer,Channel,Team_Dependency
@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('projectID', 'projectName', 'teamID', 'repoURL')
    search_fields = ('projectName', 'projectID')
    list_filter = ('teamID',)
    readonly_fields = ('projectID',)

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('skillID', 'skillName')
    search_fields = ('skillName', 'skillID')
    ordering = ('skillName',)
    readonly_fields = ('skillID',)

@admin.register(Engineer)
class EngineerAdmin(admin.ModelAdmin):
    list_display = ('engineerID', 'userID', 'teamID', 'role')
    list_filter = ('teamID', 'role')
    search_fields = ('userID', 'role')
    readonly_fields = ('engineerID',)

@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ('channelID', 'teamID', 'channelType', 'channelName')
    list_filter = ('channelType', 'teamID')
    search_fields = ('channelName', 'channelType')
    readonly_fields = ('channelID',)

@admin.register(Team_Dependency)
class TeamDependencyAdmin(admin.ModelAdmin):
    list_display = ('dependencyID', 'teamID', 'dependencyType')
    list_filter = ('teamID', 'dependencyType')
    search_fields = ('dependencyType', 'teamID')
    readonly_fields = ('dependencyID',)