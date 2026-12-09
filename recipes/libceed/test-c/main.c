// A consumer of the installed library: one of the processor backends starts.
#include <ceed.h>
#include <stdio.h>

int main(void) {
  Ceed ceed;
  const char *resource;

  if (CeedInit("/cpu/self/opt/blocked", &ceed)) return 1;
  if (CeedGetResource(ceed, &resource)) return 1;
  printf("libceed_smoke %s\n", resource);
  return CeedDestroy(&ceed);
}
