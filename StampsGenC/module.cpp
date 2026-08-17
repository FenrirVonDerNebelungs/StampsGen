#include <Windows.h>
#include <Python.h>
#ifndef STAMPPYWRAPPER_H
#include "StampPyWrapper.h"
#endif
/*
PyObject* test_buffer(PyObject* , PyObject* o) {
	Py_buffer buf_view;
	long res=PyObject_GetBuffer(o, &buf_view, PyBUF_WRITE);
	char* data = (char*)buf_view.buf;
	size_t length = buf_view.len;
	for (size_t i = 0; i < length; i++) {
		data[i] += 0x01;
	}
	PyBuffer_Release(&buf_view);
	return PyLong_FromLong(res);
}*/
PyObject* floatCode(PyObject* /*self*/, PyObject* o) {
	double fLarge = PyFloat_AsDouble(o);
	float f32 = static_cast<float>(fLarge);
	int32_t i32 = n_PyTrans::Fti(f32);
	long i64 = static_cast<long>(i32);
	return PyLong_FromLong(i64);
}
PyObject* genStamp(PyObject* /*self*/, PyObject* o) {
	Py_buffer RW_buffer;
	long res = PyObject_GetBuffer(o, &RW_buffer, PyBUF_WRITE);
	char* data = (char*)RW_buffer.buf;
	long RW_buf_len = (long)RW_buffer.len;/*cast from size_t*/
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
	{"StampNoRot", (PyCFunction)genStamp, METH_O, nullptr},
	{"floatCode", (PyCFunction)floatCode, METH_O, nullptr},
	{nullptr, nullptr, 0, nullptr}
};

static PyModuleDef StampsGenC_module = {
	PyModuleDef_HEAD_INIT,
	"StampsGenC",
	"Faster Code",
	0,
	StampsGenC_methods
};

PyMODINIT_FUNC PyInit_StampsGenC() {
	return PyModule_Create(&StampsGenC_module);
}