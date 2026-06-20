from setuptools import setup



setup(
    name='treqs-compliance',
    version='1.1.0',
    py_modules=['treqs_compliance'],
    install_requires=[
        'reportlab'
    ],
    packages=['treqs_compliance'],
        entry_points='''
        [treqs.plugins]
        compliance = treqs_compliance.main:compliance
    ''',
    extras_require={
        'dev': [
            'coverage',
            'coverage-badge'
        ]

    }

)