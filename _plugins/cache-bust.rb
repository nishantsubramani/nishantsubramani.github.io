# based on https://distresssignal.org/busting-css-cache-with-jekyll-md5-hash
# https://gist.github.com/BryanSchuetz/2ee8c115096d7dd98f294362f6a667db
module Jekyll
  module CacheBust
    class CacheDigester
      require 'digest/md5'
      require 'pathname'

      attr_accessor :file_name, :directory, :source

      def initialize(file_name:, directory: nil, source: Dir.pwd)
        self.file_name = file_name
        self.directory = directory
        self.source = source
      end

      def digest!
        [file_name, '?', Digest::MD5.hexdigest(file_contents)].join
      end

      private

      # The CSS digest covers every Sass partial plus the stylesheet entry point, so any style change gives a new URL.
      def directory_files_content
        files = Dir[File.join(source, directory, '**', '*')].reject { |f| File.directory?(f) }.sort
        files << local_path
        files.map { |f| File.read(f) }.join
      end

      def file_content
        File.read(local_path)
      end

      # assets/css/main.css is generated from assets/css/main.scss, so fall back to the .scss source.
      def local_path
        path = File.join(source, file_name[file_name.index('assets/')..])
        scss = path.sub(/\.css\z/, '.scss')
        !File.exist?(path) && File.exist?(scss) ? scss : path
      end

      def file_contents
        is_directory? ? file_content : directory_files_content
      end

      def is_directory?
        directory.nil?
      end
    end

    def bust_file_cache(file_name)
      CacheDigester.new(file_name: file_name, directory: nil, source: site_source).digest!
    end

    def bust_css_cache(file_name)
      CacheDigester.new(file_name: file_name, directory: '_sass', source: site_source).digest!
    end

    private

    def site_source
      @context.registers[:site].source
    end
  end
end

Liquid::Template.register_filter(Jekyll::CacheBust)