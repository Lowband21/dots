function git_rename_paths --description 'Rename git-tracked paths using sd'
    # Usage:
    #   git_rename_paths [--dry-run|-n] <pattern> <replacement>
    # Example:
    #   git_rename_paths -n ferrix ferrex

    set -l dryrun 0
    set -l pattern
    set -l replacement

    set -l argc (count $argv)

    if test $argc -eq 3
        # form: git_rename_paths -n pattern replacement
        if test $argv[1] = -n
            set dryrun 1
        else if test $argv[1] = --dry-run
            set dryrun 1
        else
            echo "Unknown option: $argv[1]"
            echo "Usage: git_rename_paths [--dry-run|-n] <pattern> <replacement>"
            return 1
        end
        set pattern $argv[2]
        set replacement $argv[3]
    else if test $argc -eq 2
        # form: git_rename_paths pattern replacement
        set pattern $argv[1]
        set replacement $argv[2]
    else
        echo "Usage: git_rename_paths [--dry-run|-n] <pattern> <replacement>"
        return 1
    end

    if test -z "$pattern" -o -z "$replacement"
        echo "Error: need both pattern and replacement."
        echo "Usage: git_rename_paths [--dry-run|-n] <pattern> <replacement>"
        return 1
    end

    for f in (git ls-files)
        set -l new (printf '%s\n' "$f" | sd -f i -- "$pattern" "$replacement")

        if test "$new" != "$f"
            if test $dryrun -eq 1
                echo "[dry-run] $f -> $new"
            else
                mkdir -p (dirname -- "$new")
                echo "Renaming: $f -> $new"
                git mv "$f" "$new"
            end
        end
    end
end
