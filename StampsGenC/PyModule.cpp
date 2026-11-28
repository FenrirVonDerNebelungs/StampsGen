#include <Python.h>

#ifndef STAMPPYWRAPPER_H
#include  "StampPyWrapper.h"
#endif

PyObject* floatCode(PyObject* /*self*/, PyObject* o) {
	double fLarge = PyFloat_AsDouble(o);
	float f32 = static_cast<float>(fLarge);
	int32_t i32 = n_PyTrans::Fti(f32);
	long i64 = static_cast<long>(i32);
	return PyLong_FromLong(i64);
}
PyObject* genStamp(PyObject* /*self*/, PyObject* o) {
	Py_buffer RW_buffer;
	long res = PyObject_GetBuffer(o, &RW_buffer, PyBUF_WRITABLE);
	char* data = (char*)RW_buffer.buf;
	long RW_buf_len = (long)RW_buffer.len;/*cast from size_t*/
	std::cout << "buffer len: " << RW_buf_len;
	StampPyWrapper StampGenWrap;
	unsigned char errc = StampGenWrap.run(RW_buf_len, data);
	if (errc != ECODE_OK)
		RW_buf_len = -1;
	PyBuffer_Release(&RW_buffer);
	return PyLong_FromLong(RW_buf_len);
}
static PyMethodDef StampsGenC_methods[] = {
	/* name exposed to python,
	c++ function with the implementation,
	METH_O describes argument taken: single PyObject argument*/
	{ "floatCode", (PyCFunction)floatCode, METH_O, nullptr },
	{ "genStamp", (PyCFunction)genStamp, METH_O, nullptr },
	{ nullptr, nullptr, 0, nullptr }
};

static PyModuleDef StampsGenC_module = {
	PyModuleDef_HEAD_INIT,
	"StampsGenC",
	"Faster generation of curved w/b shapes or stamps",
	0,
	StampsGenC_methods
};

PyMODINIT_FUNC PyInit_StampsGenC() {
	return PyModule_Create(&StampsGenC_module);
}