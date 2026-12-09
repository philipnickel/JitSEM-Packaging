# OCCA finds its headers, which every kernel it compiles at run time includes, through OCCA_DIR.
# Without it OCCA looks in the folder it was built in, which only existed on the build machine.
if [ -z "${OCCA_DIR:-}" ]; then
  export OCCA_DIR="${CONDA_PREFIX}"
  export _OCCA_DIR_FROM_ACTIVATION=1
fi
