# Copyright 2026-2026 the openage authors. See copying.md for legal info.

# Generates the files containing the git version at build time,
# so commits and checkouts regenerate them without reconfiguring.

if(CMAKE_SCRIPT_MODE_FILE)
	# build step: run from the source dir with VERSION_FILE set
	include("${CMAKE_CURRENT_LIST_DIR}/DetectProjectVersion.cmake")
	if(NOT USED_GIT_VERSION)
		message(FATAL_ERROR "could not determine the version from git")
	endif()

	file(READ "${VERSION_FILE}.in" content)
	string(REPLACE "@VERSION_FULL_STRING@" "${PROJECT_VERSION}" content "${content}")
	file(WRITE "${VERSION_FILE}" "${content}")
	return()
endif()


function(configure_version_file template output)
	# configures the template like configure_file,
	# but leaves the version to the build step when it comes from git.

	if(NOT USED_GIT_VERSION)
		configure_file("${template}" "${output}")
		return()
	endif()

	cmake_path(ABSOLUTE_PATH output BASE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}")
	set(VERSION_FULL_STRING "@VERSION_FULL_STRING@")
	configure_file("${template}" "${output}.in")
	set_property(GLOBAL APPEND PROPERTY SFT_VERSION_FILES "${output}")
endfunction()


function(add_version_files_command)
	# adds the build step for all files from configure_version_file.
	# its target provides the rules, ninja drops rules no target of their directory uses.

	get_property(version_files GLOBAL PROPERTY SFT_VERSION_FILES)

	# HEAD changes on checkouts, its reflog on every commit, reset and rebase
	set(git_files)
	foreach(git_file "HEAD" "logs/HEAD")
		if(EXISTS "${CMAKE_SOURCE_DIR}/.git/${git_file}")
			list(APPEND git_files "${CMAKE_SOURCE_DIR}/.git/${git_file}")
		endif()
	endforeach()

	foreach(version_file IN LISTS version_files)
		add_custom_command(
			OUTPUT "${version_file}"
			COMMAND "${CMAKE_COMMAND}" "-DVERSION_FILE=${version_file}" -P "${CMAKE_CURRENT_FUNCTION_LIST_FILE}"
			WORKING_DIRECTORY "${CMAKE_SOURCE_DIR}"
			DEPENDS
				"${version_file}.in"
				${git_files}
				"${CMAKE_CURRENT_FUNCTION_LIST_FILE}"
				"${CMAKE_CURRENT_FUNCTION_LIST_DIR}/DetectProjectVersion.cmake"
			COMMENT "Writing the git version into ${version_file}"
			VERBATIM
		)
	endforeach()

	add_custom_target(version_files ALL DEPENDS ${version_files})
endfunction()
