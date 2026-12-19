#define _POSIX_C_SOURCE 200809L
#include <dirent.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <stdio.h>
#include <time.h>
#include <pwd.h>
#include <grp.h>
#include <errno.h>

static void details(const struct stat *s){
    char mode[]="----------", date[32]="?";
    if(S_ISDIR(s->st_mode)) mode[0]='d';
    if(S_ISLNK(s->st_mode)) mode[0]='l';
    for(int i=0;i<9;i++) if(s->st_mode&(0400>>i)) mode[i+1]="rwx"[i%3];
    struct passwd *pw=getpwuid(s->st_uid);
    struct group *gr=getgrgid(s->st_gid);
    struct tm *tm=localtime(&s->st_mtime);
    if(tm) strftime(date,sizeof date,"%Y-%m-%d %H:%M",tm);
    printf("%s %lu %s %s %lld %s ",mode,(unsigned long)s->st_nlink,
           pw?pw->pw_name:"?",gr?gr->gr_name:"?",(long long)s->st_size,date);
}
int main(int argc,char **argv){
    int opt,full=0,status=0;
    while((opt=getopt(argc,argv,"l"))!=-1){
        if(opt!='l') return 2;
        full=1;
    }
    DIR *d=opendir(optind<argc?argv[optind]:".");
    if(!d){perror("opendir");return 1;}
    for(;;){
        errno=0;
        struct dirent *e=readdir(d);
        if(!e){if(errno) status=1;break;}
        if(e->d_name[0]=='.') continue;
        if(full){
            struct stat s;
            if(fstatat(dirfd(d),e->d_name,&s,AT_SYMLINK_NOFOLLOW)){
                perror(e->d_name);status=1;continue;
            }
            details(&s);
        }
        puts(e->d_name);
    }
    closedir(d);
    return status;
}
