function parse_arg --description 'Simple argument parsing utility function for find_replace'
    set -l argc (count $argv)
    switch $argc
        case 0
            echo Error: no parameters provided
        case 1
            switch $argv[1]
                case -i --ignore-case
                    set ignore_case 1
                    return 1
                case -F --fixed-strings
                    set fixed 1
                case '*'
                    echo Error: Invalid parameter: $argv
            end
        case '*'
            echo Error: Invalid number of parameters $argc
    end
end

function find_replace --description 'Find and replace all files recursively within the current directory with preview and confirmation'
    # Usage:
    #   find_replace [--ignore-case|-i] <pattern> <replacement>
    # Example:
    #   find_replace -i ferrix ferrex
    set -l pattern
    set -l replacement

    set -l argc (count $argv)

    set -l sd_cmd sd

    set ignore_case 0
    set fixed 0

    switch $argc
        case 4
            parse_arg $argv[1]
            parse_arg $argv[2]
            if test $ignore_case -eq 1; and test $fixed -eq 1
                echo finding $argv[3] as a fixed string and replacing with $argv[4] case insensitively
            else
                return 1
            end
            set pattern $argv[1]
            set replacement $argv[2]
        case 3
            parse_arg $argv[1]
            if test $ignore_case -eq 1
                echo finding $argv[2] and replacing with $argv[3] case insensitively
            else if test $fixed -eq 1
                echo finding $argv[2] as a fixed string and replacing with $argv[3]
            else
                echo Error
                echo "Usage: find_replace [--ignore-case|-i] <pattern>"
                return 1
            end
            set pattern $argv[2]
            set replacement $argv[3]
        case 2
            echo finding $argv[1] and replacing with $argv[2]
            set pattern $argv[1]
            set replacement $argv[2]
        case '*'
            echo Invalid number of parameters: $argc
            echo "Usage: find_replace [--ignore-case|-i] <pattern>"
    end

    if test -z "$pattern" -o -z "$replacement"
        echo "Error: need both pattern and replacement."
        echo "Usage: find_replace [--ignore-case|-i] <pattern> <rep
lacement>"
        return 1
    end

    if test "$ignore_case" -eq 1
        set -a sd_cmd ' -f i'
    end

    if test "$fixed" -eq 1
        set -a sd_cmd ' -F'
    end

    set -l list_files (exa --only-files -1 --absolute -R | rg '^\/')

    eval $sd_cmd -p "$pattern" "$replacement" $list_files

    if read_confirm
        eval $sd_cmd "$pattern" "$replacement" $list_files
    end
end
