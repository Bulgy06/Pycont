/*
 * Advanced Mini-Docker with AI Integration Hooks
 * ----------------------------------------------
 * Features:
 * 1. Process Isolation (PID Namespace)
 * 2. Network Isolation (Network Namespace)
 * 3. Mount Isolation (Private /proc)
 * 4. Resource Control (Cgroups v2)
 */

#define _GNU_SOURCE
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
#include <sys/mount.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <fcntl.h>
#include <string.h>
#include <errno.h>

// --- Configuration ---
#define CGROUP_DIR "/sys/fs/cgroup/adocker"
#define STACK_SIZE (1024 * 1024) // 1MB Stack

// --- Cgroup Management ---
void setup_cgroups(pid_t pid) {
    // Create cgroup directory
    mkdir(CGROUP_DIR, 0755);
    
    char path[256];
    int fd;
    
    // 1. Set Memory Limit (Example: 50MB)
    snprintf(path, sizeof(path), "%s/memory.max", CGROUP_DIR);
    fd = open(path, O_WRONLY);
    if (fd != -1) {
        write(fd, "52428800", 8); // 50MB in bytes
        close(fd);
    }

    // 2. Add Process to Cgroup
    snprintf(path, sizeof(path), "%s/cgroup.procs", CGROUP_DIR);
    fd = open(path, O_WRONLY);
    if (fd != -1) {
        char pid_str[16];
        sprintf(pid_str, "%d", pid);
        write(fd, pid_str, strlen(pid_str));
        close(fd);
        printf("[Host] Secured PID %d in Cgroup (Limit: 50MB)\n", pid);
    } else {
        fprintf(stderr, "[Host] Warning: Cgroups v2 not active. AI Sentinel may not work.\n");
    }
}

void cleanup_cgroups() {
    rmdir(CGROUP_DIR);
}

// --- Container Process ---
int container_main(void *arg) {
    // FIX IS HERE: Ensure this is char ** (double star)
    char **argv = (char **)arg;

    printf("\n=== [CONTAINER] Started ===\n");
    
    // 1. Hostname Isolation
    sethostname("container-box", 13);
    
    // 2. Mount Isolation (Private /proc)
    if (mount(NULL, "/", NULL, MS_REC | MS_PRIVATE, NULL) != 0) {
        perror("mount / private");
        return 1;
    }

    if (mount("proc", "/proc", "proc", 0, NULL) != 0) {
        perror("mount proc");
        return 1;
    }
    
    printf("[Container] Private /proc mounted.\n");
    printf("[Container] Network Stack: Isolated (Loopback only).\n");
    printf("-----------------------------\n");

    // 3. Execute Command
    // execv expects (const char *path, char *const argv[])
    // argv[0] is the path (string), argv is the list (pointer to string)
    execv(argv[0], argv);
    
    perror("execv failed");
    return 1;
}

int main(int argc, char *argv[]) {
    if (argc < 3 || strcmp(argv[1], "run") != 0) {
        fprintf(stderr, "Usage: sudo %s run <command>\n", argv[0]);
        return 1;
    }

    // Capture arguments after "run"
    char **cmd_args = &argv[2];

    printf("=== Advanced Docker Engine Starting ===\n");
    
    char *stack = malloc(STACK_SIZE);
    if (!stack) { perror("malloc"); return 1; }
    char *stack_top = stack + STACK_SIZE;

    // Create Namespaces
    pid_t pid = clone(container_main, stack_top, 
                      CLONE_NEWUTS | CLONE_NEWPID | CLONE_NEWNS | CLONE_NEWNET | SIGCHLD, 
                      cmd_args);

    if (pid == -1) { perror("clone"); return 1; }

    printf("[Host] Container PID: %d\n", pid);
    setup_cgroups(pid);
    
    waitpid(pid, NULL, 0);
    
    printf("\n[Host] Container stopped.\n");
    cleanup_cgroups();
    free(stack);
    return 0;
}
