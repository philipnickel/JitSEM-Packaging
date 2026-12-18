include ${PETSC_DIR}/lib/petsc/conf/variables
include ${PETSC_DIR}/lib/petsc/conf/rules

testdlopen: testdlopen.o
	${CLINKER} -o testdlopen testdlopen.o -lpetsc -ldl
	${RM} testdlopen.o

ex1: ex1.o
	${CLINKER} -o ex1 ex1.o ${PETSC_LIB}
	${RM} ex1.o

exocca: exocca.o
	${CLINKER} -o exocca exocca.o ${PETSC_LIB}
	${RM} exocca.o

runex1:
	${MPIEXEC} -n 1 ./ex1

# OCCA compiles the kernels at run time, with the test's C++ compiler and its installed headers
# (OCCA_DIR, as the workspace sets it)
runexocca:
	OCCA_DIR="$${PREFIX}" OCCA_CXX="$${CXX}" OCCA_CACHE_DIR="$${PWD}/occa-cache" ${MPIEXEC} -n 2 ./exocca

include ${PETSC_DIR}/lib/petsc/conf/test
