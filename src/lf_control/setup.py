from setuptools import setup

package_name = 'lf_control'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    maintainer='Kelompok 1 ELINS',
    maintainer_email='kelompok1@example.org',
    description='IR reflectance line controller for the Kelompok 1 line follower.',
    license='NOASSERTION',
    entry_points={'console_scripts': ['line_follower = lf_control.line_follower:main']},
)
